"""
Asynchronous Scheduler Subsystem.
Allows plugins and subsystems to schedule timers, reminders, and recurring async jobs.
"""

import asyncio
import uuid
import time
from dataclasses import dataclass, field
from typing import Callable, Awaitable, Dict
from cal.core.logging import get_logger

logger = get_logger(__name__)

ScheduledJob = Callable[[], Awaitable[None]] | Callable[[], None]


@dataclass
class JobRegistration:
    job_id: str
    name: str
    job_func: ScheduledJob
    delay_seconds: float
    is_recurring: bool = False
    interval_seconds: float = 0.0
    task: asyncio.Task[None] | None = None


class SchedulerManager:
    """Manages one-shot timers and recurring async jobs."""

    def __init__(self) -> None:
        self._jobs: Dict[str, JobRegistration] = {}

    def schedule_timer(self, name: str, delay_seconds: float, job: ScheduledJob) -> str:
        """Schedule a one-shot timer job."""
        job_id = f"job_{uuid.uuid4().hex[:8]}"
        reg = JobRegistration(
            job_id=job_id,
            name=name,
            job_func=job,
            delay_seconds=delay_seconds,
            is_recurring=False
        )
        reg.task = asyncio.create_task(self._timer_worker(reg))
        self._jobs[job_id] = reg
        logger.info("Scheduled timer job", job_id=job_id, name=name, delay_seconds=delay_seconds)
        return job_id

    def schedule_recurring(self, name: str, interval_seconds: float, job: ScheduledJob) -> str:
        """Schedule a recurring async background job."""
        job_id = f"cron_{uuid.uuid4().hex[:8]}"
        reg = JobRegistration(
            job_id=job_id,
            name=name,
            job_func=job,
            delay_seconds=interval_seconds,
            is_recurring=True,
            interval_seconds=interval_seconds
        )
        reg.task = asyncio.create_task(self._recurring_worker(reg))
        self._jobs[job_id] = reg
        logger.info("Scheduled recurring job", job_id=job_id, name=name, interval_seconds=interval_seconds)
        return job_id

    def cancel_job(self, job_id: str) -> bool:
        """Cancel a scheduled timer or recurring job."""
        if job_id in self._jobs:
            reg = self._jobs[job_id]
            if reg.task:
                reg.task.cancel()
            del self._jobs[job_id]
            logger.info("Cancelled scheduled job", job_id=job_id)
            return True
        return False

    async def _timer_worker(self, reg: JobRegistration) -> None:
        try:
            await asyncio.sleep(reg.delay_seconds)
            res = reg.job_func()
            if asyncio.iscoroutine(res) or isinstance(res, Awaitable):
                await res
        except asyncio.CancelledError:
            pass
        except Exception as exc:
            logger.error("Error running timer job", name=reg.name, error=str(exc))
        finally:
            self._jobs.pop(reg.job_id, None)

    async def _recurring_worker(self, reg: JobRegistration) -> None:
        try:
            while True:
                await asyncio.sleep(reg.interval_seconds)
                res = reg.job_func()
                if asyncio.iscoroutine(res) or isinstance(res, Awaitable):
                    await res
        except asyncio.CancelledError:
            pass
        except Exception as exc:
            logger.error("Error in recurring job worker", name=reg.name, error=str(exc))
