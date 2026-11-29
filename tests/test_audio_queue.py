"""Audio delivery isolation without real media services."""
import asyncio
from types import SimpleNamespace

from custom_components.herald.audio_queue import AudioQueue


def test_one_target_waits_but_another_target_runs():
    async def run():
        states = {"one": "IDLE", "two": "IDLE"}
        reports, calls = [], []
        q = AudioQueue(lambda key: states[key], reports.append, poll=.001, start_timeout=.02, finish_timeout=.1)
        async def send(key, label):
            calls.append(label)
            states[key] = "SPEAKING"
        q.submit("one", lambda: send("one", "a"))
        q.submit("one", lambda: send("one", "b"))
        q.submit("two", lambda: send("two", "c"))
        await asyncio.sleep(.008)
        assert calls == ["a", "c"]
        states["one"] = "IDLE"
        await asyncio.sleep(.008)
        assert calls == ["a", "c", "b"]
        states.update(one="IDLE", two="IDLE")
        await q.async_shutdown()
    asyncio.run(run())


def test_failure_does_not_retry_or_block_next_job():
    async def run():
        reports, calls = [], []
        q = AudioQueue(lambda _: "IDLE", reports.append, poll=.001, start_timeout=.002, finish_timeout=.008)
        async def fail():
            calls.append("failure")
            raise ValueError("private text must not escape")
        async def send(): calls.append("ok")
        q.submit("one", fail)
        q.submit("two", send)
        await asyncio.sleep(.02)
        assert calls == ["failure", "ok"]
        assert reports[0]["status"] == "error"
        assert "private" not in str(reports)
        await q.async_shutdown()
    asyncio.run(run())


def test_unconfirmed_playback_never_immediately_sends_next():
    async def run():
        calls, reports = [], []
        q = AudioQueue(lambda _: "IDLE", reports.append, poll=.001, start_timeout=.003, finish_timeout=.02)
        async def send(): calls.append(1)
        q.submit("one", send)
        q.submit("one", send)
        await asyncio.sleep(.012)
        assert calls == [1]
        await q.async_shutdown()
        assert calls == [1]  # unloading discards pending speech
    asyncio.run(run())


def test_priority_expiry_and_shutdown():
    async def run():
        state, calls, reports = ["SPEAKING"], [], []
        q = AudioQueue(lambda _: state[0], reports.append, poll=.001, start_timeout=.002, finish_timeout=.03)
        async def send(label):
            calls.append(label)
            state[0] = "SPEAKING"
        q.submit("one", lambda: send("ordinary"), ttl=.001)
        q.submit("one", lambda: send("critical"), priority=0)
        await asyncio.sleep(.005)
        state[0] = "IDLE"
        await asyncio.sleep(.005)
        assert calls == ["critical"]
        state[0] = "IDLE"
        await asyncio.sleep(.005)
        assert calls == ["critical"]
        assert any(x.get("reason") == "expired" for x in reports)
        await q.async_shutdown()
        assert q.submit("one", lambda: send("late"))["reason"] == "shutdown"
    asyncio.run(run())


def test_enabled_router_queues_tts_speak_instead_of_sending_inline():
    from unittest.mock import AsyncMock

    from custom_components.herald.models import HeraldConfig
    from custom_components.herald.router import HeraldRouter
    async def run():
        state = SimpleNamespace(state="paused", attributes={"alice_state": "IDLE"})
        hass = SimpleNamespace(states=SimpleNamespace(get=lambda _: state), services=SimpleNamespace(async_call=AsyncMock()), bus=SimpleNamespace(async_fire=lambda *args: None))
        router = HeraldRouter(hass, HeraldConfig.from_raw({"presence": {"audio_queue_enabled": True}}), None, None, None)
        result = await router._async_send_media_tts_target(channel=SimpleNamespace(data={}, name="synthetic"), service="tts.speak", target_entity_id="media_player.synthetic", title="", message="fixture", delivery_room="synthetic", context=SimpleNamespace(metadata={}, level="info", flow="system_events"), target_data={"engine_entity_id": "tts.synthetic"})
        assert result["status"] == "queued"
        hass.services.async_call.assert_not_awaited()
        await asyncio.sleep(.002)
        hass.services.async_call.assert_awaited_once()
        await router._audio.async_shutdown()
    asyncio.run(run())
