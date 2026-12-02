from enum import StrEnum
from typing import Self


class ErrorBodyCode(StrEnum):
    ACCESS_DENIED = "access_denied"
    BAD_REQUEST = "bad_request"
    BILLING_DISABLED = "billing_disabled"
    BUSY = "busy"
    EMAIL_NOT_ALLOWED = "email_not_allowed"
    INTERNAL = "internal"
    INVALID_KEY = "invalid_key"
    MISSING_KEY = "missing_key"
    NOT_FOUND = "not_found"
    NO_ACCOUNT = "no_account"
    NO_CREDITS = "no_credits"
    OWNER_ONLY = "owner_only"
    PRODUCT_UNAVAILABLE = "product_unavailable"
    QUERY_ID_STALE = "query_id_stale"
    RATE_LIMITED = "rate_limited"
    REQUEST_REJECTED = "request_rejected"
    UPSTREAM_ERROR = "upstream_error"
    UPSTREAM_RATE_LIMITED = "upstream_rate_limited"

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
