from dataclasses import dataclass
from typing import Any, Dict, List


MAX_MEMORY_RECORDS = 3


@dataclass(frozen=True)
class TraceStep:
    step_index: int
    operation: str
    input_record: Any
    stored_snapshot: List[Any]
    returned_snapshot: List[Any]


class BoundedConversationMemory:
    """Simulated in-memory store keeping up to MAX_MEMORY_RECORDS items in arrival order."""

    def __init__(self, max_records: int = MAX_MEMORY_RECORDS) -> None:
        if not isinstance(max_records, int) or isinstance(max_records, bool) or max_records < 1:
            raise ValueError("max_records must be a positive integer")
        self._max_records = max_records
        self._records: List[Any] = []
        self._trace: List[TraceStep] = []

    @property
    def max_records(self) -> int:
        return self._max_records

    def add(self, record: Any) -> List[Any]:
        if record is None or (isinstance(record, str) and record.strip() == ""):
            raise ValueError("record must be non-empty")

        self._records.append(record)
        if len(self._records) > self._max_records:
            overflow = len(self._records) - self._max_records
            del self._records[:overflow]

        current_copy = list(self._records)
        self._trace.append(
            TraceStep(
                step_index=len(self._trace) + 1,
                operation="add",
                input_record=record,
                stored_snapshot=list(self._records),
                returned_snapshot=list(current_copy),
            )
        )
        return current_copy

    def get_records(self) -> List[Any]:
        snapshot = list(self._records)
        self._trace.append(
            TraceStep(
                step_index=len(self._trace) + 1,
                operation="get_records",
                input_record=None,
                stored_snapshot=list(self._records),
                returned_snapshot=list(snapshot),
            )
        )
        return snapshot

    def get_trace(self) -> List[Dict[str, Any]]:
        return [
            {
                "step": item.step_index,
                "operation": item.operation,
                "input": item.input_record,
                "stored": list(item.stored_snapshot),
                "returned": list(item.returned_snapshot),
            }
            for item in self._trace
        ]

    def verify_invariant(self) -> bool:
        if len(self._records) > self._max_records:
            return False

        added_sequence = [
            step.input_record for step in self._trace if step.operation == "add"
        ]
        expected_tail = added_sequence[-self._max_records :] if added_sequence else []
        if self._records != expected_tail:
            return False

        for step in self._trace:
            if len(step.stored_snapshot) > self._max_records:
                return False
            if step.returned_snapshot != step.stored_snapshot:
                return False

        return True
