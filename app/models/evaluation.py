from dataclasses import dataclass
from typing import Any


@dataclass
class RecruitmentEvaluation:
    report: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "report": self.report,
        }