from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.poll_option import PollOption


T = TypeVar("T", bound="Poll")


@_attrs_define
class Poll:
    """
    Attributes:
        options (list[PollOption]):
        total_votes (int): The sum of the votes of the options.
        is_final (bool): `true` when the poll has ended and the counts do not change.
        ends_at (datetime.datetime | Unset): When the poll ends (UTC). Absent when X does not send it.
        duration_minutes (int | Unset): The length of the poll in minutes.
        updated_at (datetime.datetime | Unset): When X last counted the votes (UTC). Absent when X does not send it.
    """

    options: list[PollOption]
    total_votes: int
    is_final: bool
    ends_at: datetime.datetime | Unset = UNSET
    duration_minutes: int | Unset = UNSET
    updated_at: datetime.datetime | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        options = []
        for options_item_data in self.options:
            options_item = options_item_data.to_dict()
            options.append(options_item)

        total_votes = self.total_votes

        is_final = self.is_final

        ends_at: str | Unset = UNSET
        if not isinstance(self.ends_at, Unset):
            ends_at = self.ends_at.isoformat()

        duration_minutes = self.duration_minutes

        updated_at: str | Unset = UNSET
        if not isinstance(self.updated_at, Unset):
            updated_at = self.updated_at.isoformat()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "options": options,
                "total_votes": total_votes,
                "is_final": is_final,
            }
        )
        if ends_at is not UNSET:
            field_dict["ends_at"] = ends_at
        if duration_minutes is not UNSET:
            field_dict["duration_minutes"] = duration_minutes
        if updated_at is not UNSET:
            field_dict["updated_at"] = updated_at

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.poll_option import PollOption  # noqa: PLC0415

        d = dict(src_dict)
        options = []
        _options = d.pop("options")
        for options_item_data in _options:
            options_item = PollOption.from_dict(options_item_data)

            options.append(options_item)

        total_votes = d.pop("total_votes")

        is_final = d.pop("is_final")

        _ends_at = d.pop("ends_at", UNSET)
        ends_at: datetime.datetime | Unset
        if isinstance(_ends_at, Unset):
            ends_at = UNSET
        else:
            ends_at = datetime.datetime.fromisoformat(_ends_at)

        duration_minutes = d.pop("duration_minutes", UNSET)

        _updated_at = d.pop("updated_at", UNSET)
        updated_at: datetime.datetime | Unset
        if isinstance(_updated_at, Unset):
            updated_at = UNSET
        else:
            updated_at = datetime.datetime.fromisoformat(_updated_at)

        poll = cls(
            options=options,
            total_votes=total_votes,
            is_final=is_final,
            ends_at=ends_at,
            duration_minutes=duration_minutes,
            updated_at=updated_at,
        )

        poll.additional_properties = d
        return poll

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
