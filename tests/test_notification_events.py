"""Regression tests for the producer/delivery boundary."""
import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock

from custom_components.herald.const import DATA_COORDINATORS, DOMAIN
from custom_components.herald.notification_policies import NotificationPolicyManager
from custom_components.herald.services import _async_receive_notification


def test_failure_is_contained_and_critical_is_not_batched():
    async def run():
        handler = AsyncMock(side_effect=RuntimeError("synthetic private payload"))
        hass = SimpleNamespace(data={DOMAIN: {DATA_COORDINATORS: {"test": SimpleNamespace(async_handle_service_notify=handler)}}})
        await _async_receive_notification(hass, {"event": "test", "message": "test", "level": "critical", "summarize": True})
        assert handler.await_args.args[0]["immediately"] is True
        assert handler.await_args.args[0]["summarize"] is False
        # Invalid input is likewise confined to the consumer.
        await _async_receive_notification(hass, {"unexpected": "synthetic"})
        assert handler.await_count == 1
    asyncio.run(run())


def test_event_delivery_keeps_static_registry_and_ignores_nested_payload(tmp_path):
    (tmp_path / "automations.yaml").write_text('''
- id: producer
  action:
    - event: herald_notification
      event_data:
        event: fixture_event
        message: fixture
        flow: system_events
        context:
          event: herald_notification
          event_data: {event: must_not_discover, message: nested}
''')
    manager = NotificationPolicyManager(tmp_path)
    assert set(manager.scan(channels={}, states={})) == {"fixture_event"}
