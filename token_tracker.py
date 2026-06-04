from dataclasses import dataclass, field
from datetime import datetime, timezone
import json
import re


@dataclass
class UsageRecord:
    provider: str
    model: str
    operation: str
    input_tokens: int
    output_tokens: int
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).strftime("%H:%M %d %B"))


class TokenTracker:
    def __init__(self, log_file: str | None = "usage.jsonl"):
        self.records: list[UsageRecord] = []
        self.log_file = log_file

    def track(self, record: UsageRecord) -> None:
        self.records.append(record)
        if self.log_file:
            self._log(record)

    def _log(self, record: UsageRecord) -> None:
        entry = {
            "ts": record.timestamp,
            "operation": record.operation,
            "model": record.model,
            "total_tokens": record.input_tokens + record.output_tokens,
            "input_tokens": record.input_tokens,
            "output_tokens": record.output_tokens,
            "provider": record.provider,
        }
        with open(self.log_file, "a") as f:
            f.write(json.dumps(entry) + "\n")

    @property
    def total_input(self) -> int:
        return sum(r.input_tokens for r in self.records)

    @property
    def total_output(self) -> int:
        return sum(r.output_tokens for r in self.records)

    @property
    def total_tokens(self) -> int:
        return self.total_input + self.total_output


def track(response, tracker: TokenTracker, operation: str, provider: str | None = "openai") -> UsageRecord:
    usage = response.usage
    record = UsageRecord(
        provider=provider,
        model=re.sub(r"-\d{4}-\d{2}-\d{2}$", "", response.model),
        operation=operation,
        input_tokens=usage.prompt_tokens,
        output_tokens=usage.completion_tokens,
    )
    tracker.track(record)
    return record
