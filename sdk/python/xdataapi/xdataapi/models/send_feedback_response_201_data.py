from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.send_feedback_response_201_data_kind import SendFeedbackResponse201DataKind
from ..models.send_feedback_response_201_data_status import SendFeedbackResponse201DataStatus

T = TypeVar("T", bound="SendFeedbackResponse201Data")


@_attrs_define
class SendFeedbackResponse201Data:
    """
    Attributes:
        id (str):  Example: fb_3f9a0c41d2e87b65.
        kind (SendFeedbackResponse201DataKind):
        status (SendFeedbackResponse201DataStatus):
        created_at (datetime.datetime):
    """

    id: str
    kind: SendFeedbackResponse201DataKind
    status: SendFeedbackResponse201DataStatus
    created_at: datetime.datetime
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        id = self.id

        kind = self.kind.value

        status = self.status.value

        created_at = self.created_at.isoformat()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "id": id,
                "kind": kind,
                "status": status,
                "created_at": created_at,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        id = d.pop("id")

        kind = SendFeedbackResponse201DataKind(d.pop("kind"))

        status = SendFeedbackResponse201DataStatus(d.pop("status"))

        created_at = datetime.datetime.fromisoformat(d.pop("created_at"))

        send_feedback_response_201_data = cls(
            id=id,
            kind=kind,
            status=status,
            created_at=created_at,
        )

        send_feedback_response_201_data.additional_properties = d
        return send_feedback_response_201_data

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
