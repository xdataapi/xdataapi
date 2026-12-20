from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.feedback_kind import FeedbackKind
from ..models.feedback_status import FeedbackStatus

T = TypeVar("T", bound="Feedback")


@_attrs_define
class Feedback:
    """One feedback report of your account: a bug, an idea or a missing capability, with the status the
    team gave it and the team's note.

        Attributes:
            id (str):  Example: fb_3f9a0c41d2e87b65.
            kind (FeedbackKind):
            status (FeedbackStatus): `new` until the team reads it; `triaged` when it is on the list; `shipped` or
                `declined` at the end.
            message (str):
            endpoint (None | str): The endpoint or tool the report is about
            request_id (None | str): The `request_id` of the failed call
            note (None | str): The note of the team
            created_at (datetime.datetime):
            updated_at (datetime.datetime):
    """

    id: str
    kind: FeedbackKind
    status: FeedbackStatus
    message: str
    endpoint: None | str
    request_id: None | str
    note: None | str
    created_at: datetime.datetime
    updated_at: datetime.datetime
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        id = self.id

        kind = self.kind.value

        status = self.status.value

        message = self.message

        endpoint: None | str
        endpoint = self.endpoint

        request_id: None | str
        request_id = self.request_id

        note: None | str
        note = self.note

        created_at = self.created_at.isoformat()

        updated_at = self.updated_at.isoformat()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "id": id,
                "kind": kind,
                "status": status,
                "message": message,
                "endpoint": endpoint,
                "request_id": request_id,
                "note": note,
                "created_at": created_at,
                "updated_at": updated_at,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        id = d.pop("id")

        kind = FeedbackKind(d.pop("kind"))

        status = FeedbackStatus(d.pop("status"))

        message = d.pop("message")

        def _parse_endpoint(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        endpoint = _parse_endpoint(d.pop("endpoint"))

        def _parse_request_id(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        request_id = _parse_request_id(d.pop("request_id"))

        def _parse_note(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        note = _parse_note(d.pop("note"))

        created_at = datetime.datetime.fromisoformat(d.pop("created_at"))

        updated_at = datetime.datetime.fromisoformat(d.pop("updated_at"))

        feedback = cls(
            id=id,
            kind=kind,
            status=status,
            message=message,
            endpoint=endpoint,
            request_id=request_id,
            note=note,
            created_at=created_at,
            updated_at=updated_at,
        )

        feedback.additional_properties = d
        return feedback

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
