"""Bounded, ephemeral speech lanes; command acceptance is not playback completion."""

from __future__ import annotations

import asyncio
import heapq
from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field
from typing import Any


@dataclass(order=True)
class _Job:
    priority: int
    sequence: int
    expires: float = field(compare=False)
    send: Callable[[], Awaitable[Any]] = field(compare=False)


class AudioQueue:
    """One worker per physical player; never interrupt or replay uncertain sends."""

    def __init__(self, state: Callable[[str], str], report: Callable[[dict], None], *,
                 poll: float = .25, start_timeout: float = 8, finish_timeout: float = 180) -> None:
        self._state, self._report = state, report
        self._poll, self._start_timeout, self._finish_timeout = poll, start_timeout, finish_timeout
        self._lanes: dict[str, list[_Job]] = {}
        self._workers: dict[str, asyncio.Task] = {}
        self._sequence = 0
        self._closed = False

    def submit(self, target: str, send: Callable[[], Awaitable[Any]], *,
               priority: int = 10, ttl: float = 120) -> dict:
        if self._closed:
            return {"status": "dropped", "reason": "shutdown"}
        if sum(map(len, self._lanes.values())) + len(self._workers) >= 100:
            return {"status": "dropped", "reason": "audio_queue_full"}
        self._sequence += 1
        job = _Job(priority, self._sequence, asyncio.get_running_loop().time() + ttl, send)
        heapq.heappush(self._lanes.setdefault(target, []), job)
        if target not in self._workers:
            # call_soon/task scheduling cannot execute user code before the caller returns.
            self._workers[target] = asyncio.create_task(self._run(target))
        return {"status": "queued", "audio_job": job.sequence, "target_entity_id": target}

    async def _wait(self, target: str, predicate: Callable[[str], bool], timeout: float) -> bool:
        deadline = asyncio.get_running_loop().time() + timeout
        while True:
            if predicate(self._state(target)):
                return True
            if asyncio.get_running_loop().time() >= deadline:
                return False
            await asyncio.sleep(self._poll)

    async def _run(self, target: str) -> None:
        try:
            while self._lanes[target] and not self._closed:
                # Let higher-priority arrivals overtake only pending speech, never active speech.
                if not await self._wait(target, lambda s: s == "IDLE", self._finish_timeout):
                    for job in self._lanes[target]:
                        self._report({"target_entity_id": target, "audio_job": job.sequence,
                                      "status": "dropped", "reason": "player_busy_or_unavailable"})
                    self._lanes[target].clear()
                    break
                job = heapq.heappop(self._lanes[target])
                result = {"target_entity_id": target, "audio_job": job.sequence}
                if asyncio.get_running_loop().time() >= job.expires:
                    self._report({**result, "status": "dropped", "reason": "expired"})
                    continue
                try:
                    delivered = await job.send()
                    if isinstance(delivered, dict) and delivered.get("status") == "dropped":
                        self._report({**result, "status": "dropped", "reason": delivered.get("reason")})
                        continue
                    started = await self._wait(target, lambda s: s == "SPEAKING", self._start_timeout)
                    if started:
                        completed = await self._wait(target, lambda s: s == "IDLE", self._finish_timeout)
                    else:
                        completed = False
                    self._report({**result, "status": "completed" if completed else "unconfirmed"})
                    if not completed:
                        # Fail closed. Without a confirmed end, discard this lane's pending
                        # speech instead of sending it over an uncertain active utterance.
                        for pending in self._lanes[target]:
                            self._report({"target_entity_id": target, "audio_job": pending.sequence,
                                          "status": "dropped", "reason": "previous_playback_unconfirmed"})
                        self._lanes[target].clear()
                        # Quarantine the player after uncertain acceptance/completion.
                        await asyncio.sleep(self._finish_timeout)
                except Exception as err:  # transport outcome may be ambiguous; never retry
                    self._report({**result, "status": "error", "error_type": type(err).__name__})
                    for pending in self._lanes[target]:
                        self._report({"target_entity_id": target, "audio_job": pending.sequence,
                                      "status": "dropped", "reason": "previous_send_failed"})
                    self._lanes[target].clear()
                    await asyncio.sleep(self._finish_timeout)
        finally:
            self._workers.pop(target, None)
            self._lanes.pop(target, None)

    async def async_shutdown(self) -> None:
        """Discard ephemeral speech on unload; never flush it into the home."""
        self._closed = True
        tasks = list(self._workers.values())
        for task in tasks:
            task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)
