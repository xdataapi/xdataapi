from enum import StrEnum
from typing import Self


class SendFeedbackResponse201DataKind(StrEnum):
    BUG = "bug"
    IDEA = "idea"
    MISSING_CAPABILITY = "missing_capability"

    def __str__(self) -> str:
        return str(self.value)

    @classmethod
    def _missing_(cls, value: object) -> Self | None:
        # A value that this version of the SDK does not know: keep it, so that the response still parses.
        # `.value` and `str()` give it as the API sent it, and it compares equal to that string.
        if not isinstance(value, str):
            return None
        member = str.__new__(cls, value)
        member._name_ = value.upper()
        member._value_ = value
        return member
