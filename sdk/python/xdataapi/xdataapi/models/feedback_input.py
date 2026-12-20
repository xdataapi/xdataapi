from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.feedback_input_kind import FeedbackInputKind
from ..types import UNSET, Unset

T = TypeVar("T", bound="FeedbackInput")


@_attrs_define
class FeedbackInput:
    """
    Attributes:
        kind (FeedbackInputKind): `bug`: a call failed or gave wrong data. `idea`: an improvement. `missing_capability`:
            an endpoint or field you need does not exist.
        message (str): What happened or what is missing. Trimmed.
        endpoint (str | Unset): The endpoint or MCP tool concerned. Example: GET /v1/users/{handle}.
        request_id (str | Unset): The `request_id` of the call that failed.
    """

    kind: FeedbackInputKind
    message: str
    endpoint: str | Unset = UNSET
    request_id: str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        kind = self.kind.value

        message = self.message

        endpoint = self.endpoint

        request_id = self.request_id

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "kind": kind,
                "message": message,
            }
        )
        if endpoint is not UNSET:
            field_dict["endpoint"] = endpoint
        if request_id is not UNSET:
            field_dict["request_id"] = request_id

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        kind = FeedbackInputKind(d.pop("kind"))

        message = d.pop("message")

        endpoint = d.pop("endpoint", UNSET)

        request_id = d.pop("request_id", UNSET)

        feedback_input = cls(
            kind=kind,
            message=message,
            endpoint=endpoint,
            request_id=request_id,
        )

        feedback_input.additional_properties = d
        return feedback_input

    @property
    def additional_keys(self) -> list[str]:
        return list(self.additional_properties.keys())

    def __getitem__(self, key: str) -> Any:
        return self.additional_properties[key]

    def __setitem__(self, key: str, value: Any) -> None:
        self.additional_properties[key] = value

    def __delitem__(self, key: str) -> None:
        del self.additional_properties[key]

    def __contains__(self, key: str) -> bool:
        return key in self.additional_properties
