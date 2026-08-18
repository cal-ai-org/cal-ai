"""
Unit tests for Scheduler Subsystem.
"""

import pytest
import asyncio
from cal.scheduler.manager import SchedulerManager


def test_scheduler_timer():
    async def _run():
        sched = SchedulerManager()
        triggered = False

        async def timer_cb():
            nonlocal triggered
            triggered = True

        job_id = sched.schedule_timer("test_timer", 0.05, timer_cb)
        await asyncio.sleep(0.1)
        assert triggered is True

    asyncio.run(_run())
