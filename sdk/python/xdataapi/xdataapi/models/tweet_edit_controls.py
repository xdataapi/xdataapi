from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

T = TypeVar("T", bound="TweetEditControls")


@_attrs_define
class TweetEditControls:
    """Whether the tweet can still be edited, as in the X API v2.

    Attributes:
        edits_remaining (int):
        is_edit_eligible (bool):
        editable_until (datetime.datetime):
    """

    edits_remaining: int
    is_edit_eligible: bool
    editable_until: datetime.datetime
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        edits_remaining = self.edits_remaining

        is_edit_eligible = self.is_edit_eligible

        editable_until = self.editable_until.isoformat()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "edits_remaining": edits_remaining,
                "is_edit_eligible": is_edit_eligible,
                "editable_until": editable_until,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        edits_remaining = d.pop("edits_remaining")

        is_edit_eligible = d.pop("is_edit_eligible")

        editable_until = datetime.datetime.fromisoformat(d.pop("editable_until"))

        tweet_edit_controls = cls(
            edits_remaining=edits_remaining,
            is_edit_eligible=is_edit_eligible,
            editable_until=editable_until,
        )

        tweet_edit_controls.additional_properties = d
        return tweet_edit_controls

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
