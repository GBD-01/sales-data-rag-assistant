"""轻量级模型调用 token 统计。"""

from dataclasses import asdict, dataclass
from typing import Any


@dataclass
class UsageTotals:
    calls: int = 0
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0
    missing_usage: int = 0

    def add(self, response: Any) -> None:
        self.calls += 1
        usage = getattr(response, "usage", None)
        if usage is None:
            self.missing_usage += 1
            return

        prompt = int(getattr(usage, "prompt_tokens", 0) or 0)
        completion = int(getattr(usage, "completion_tokens", 0) or 0)
        total = getattr(usage, "total_tokens", None)
        self.prompt_tokens += prompt
        self.completion_tokens += completion
        self.total_tokens += int(total if total is not None else prompt + completion)

    def snapshot(self) -> dict[str, int]:
        return asdict(self)


_TOTALS = UsageTotals()


def reset_usage() -> None:
    """清空当前进程内的统计，供每道评测题开始前调用。"""
    global _TOTALS
    _TOTALS = UsageTotals()


def record_usage(response: Any) -> None:
    _TOTALS.add(response)


def get_usage() -> dict[str, int]:
    return _TOTALS.snapshot()
