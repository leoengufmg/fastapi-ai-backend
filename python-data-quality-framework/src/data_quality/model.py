from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass(frozen=True)
class Issue:
    code: str
    message: str
    column: str | None = None
    row: str | None = None
    count: int = 1


@dataclass
class Report:
    operation: str
    stats: dict[str, int] = field(default_factory=dict)
    issues: list[Issue] = field(default_factory=list)
    differences: list[dict[str, Any]] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.issues

    def to_dict(self) -> dict[str, Any]:
        return {
            "operation": self.operation,
            "ok": self.ok,
            "stats": self.stats,
            "issues": [asdict(issue) for issue in self.issues],
            "differences": self.differences,
        }
