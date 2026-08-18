"""
Metrics and Telemetry Collector for Cal.
Tracks component latencies, counters, system resource utilization, and error frequencies.
"""

import time
import os
import psutil # type: ignore
from dataclasses import dataclass, field
from typing import Dict, List, Any
from cal.core.logging import get_logger

logger = get_logger(__name__)


@dataclass
class MetricPoint:
    name: str
    value: float
    timestamp: float = field(default_factory=time.time)
    tags: Dict[str, str] = field(default_factory=dict)


class TelemetryCollector:
    """Centralized metrics collection service."""

    def __init__(self) -> None:
        self._latencies: Dict[str, List[float]] = {}
        self._counters: Dict[str, int] = {}
        self._start_time: float = time.time()

    def record_latency(self, component: str, latency_ms: float) -> None:
        """Record component execution time in milliseconds."""
        if component not in self._latencies:
            self._latencies[component] = []
        self._latencies[component].append(latency_ms)
        # Cap window at 500 records
        if len(self._latencies[component]) > 500:
            self._latencies[component].pop(0)

    def increment_counter(self, metric_name: str, count: int = 1) -> None:
        """Increment a counter metric."""
        self._counters[metric_name] = self._counters.get(metric_name, 0) + count

    def get_average_latency(self, component: str) -> float:
        """Return average recorded latency for a component."""
        records = self._latencies.get(component, [])
        if not records:
            return 0.0
        return sum(records) / len(records)

    def get_system_stats(self) -> Dict[str, Any]:
        """Fetch current CPU, Memory, and Uptime metrics."""
        process = psutil.Process(os.getpid()) if 'psutil' in globals() else None
        memory_mb = process.memory_info().rss / (1024 * 1024) if process else 0.0
        cpu_percent = process.cpu_percent(interval=None) if process else 0.0

        return {
            "uptime_seconds": round(time.time() - self._start_time, 2),
            "memory_usage_mb": round(memory_mb, 2),
            "cpu_percent": round(cpu_percent, 2),
            "counters": dict(self._counters),
            "average_latencies_ms": {
                comp: round(self.get_average_latency(comp), 2)
                for comp in self._latencies
            }
        }
