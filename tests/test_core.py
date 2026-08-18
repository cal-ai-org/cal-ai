"""
Unit tests for Core Subsystem (EventBus, DI Container, Lifecycle, Config).
"""

import pytest
import asyncio
from cal.core.bus import EventBus, Event
from cal.core.di import Container
from cal.core.lifecycle import LifecycleManager, LifecycleState
from cal.configuration.loader import ConfigLoader


def test_event_bus_pub_sub():
    async def _run():
        bus = EventBus()
        received_events = []

        async def handler(evt: Event):
            received_events.append(evt.payload.get("msg"))

        bus.subscribe("test.event", handler)
        await bus.publish(Event(name="test.event", payload={"msg": "hello"}))

        assert len(received_events) == 1
        assert received_events[0] == "hello"

    asyncio.run(_run())


def test_di_container():
    container = Container()

    class ServiceABC:
        pass

    class ServiceImpl(ServiceABC):
        def getValue(self): return 42

    container.register_singleton(ServiceABC, ServiceImpl())
    svc = container.resolve(ServiceABC)
    assert svc.getValue() == 42


def test_lifecycle_manager():
    async def _run():
        mgr = LifecycleManager()
        started = False

        async def startup_hook():
            nonlocal started
            started = True

        mgr.register_startup_hook("test", startup_hook)
        await mgr.start()

        assert mgr.state == LifecycleState.RUNNING
        assert started is True

    asyncio.run(_run())
