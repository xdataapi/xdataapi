from enum import StrEnum
from typing import Self


class UserTimelineReason(StrEnum):
    AGE_RESTRICTED = "age_restricted"
    DEACTIVATED = "deactivated"
    NONEXISTENT = "nonexistent"
    NOT_FOUND = "not_found"
    NO_PUBLIC_TWEETS = "no_public_tweets"
    PROTECTED = "protected"
    SUSPENDED = "suspended"
    UNAVAILABLE = "unavailable"
    WITHHELD = "withheld"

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
