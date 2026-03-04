"""
report_data.py – Estructuras de datos para el sistema de reportería.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class TestResult:
    """Almacena el resultado de un test individual."""
    node_id: str
    name: str
    class_name: str
    status: str  # passed | failed | skipped | error
    duration: float = 0.0
    error_message: str = ""
    traceback: str = ""
    screenshot_base64: str = ""
    log_output: str = ""
    markers: list = field(default_factory=list)
    timestamp: str = field(
        default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    )


@dataclass
class SuiteResult:
    """Almacena el resultado agregado de toda la suite."""
    suite_name: str = "Test Suite"
    environment: str = ""
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    tests: list = field(default_factory=list)

    @property
    def total(self) -> int:
        return len(self.tests)

    @property
    def passed(self) -> int:
        return sum(1 for t in self.tests if t.status == "passed")

    @property
    def failed(self) -> int:
        return sum(1 for t in self.tests if t.status == "failed")

    @property
    def skipped(self) -> int:
        return sum(1 for t in self.tests if t.status == "skipped")

    @property
    def errors(self) -> int:
        return sum(1 for t in self.tests if t.status == "error")

    @property
    def total_duration(self) -> float:
        if self.start_time and self.end_time:
            return (self.end_time - self.start_time).total_seconds()
        return sum(t.duration for t in self.tests)

    @property
    def pass_rate(self) -> float:
        if self.total == 0:
            return 0.0
        return (self.passed / self.total) * 100

    @property
    def status(self) -> str:
        if self.failed > 0 or self.errors > 0:
            return "FAILED"
        return "PASSED"
