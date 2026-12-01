from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

T = TypeVar("T", bound="TypeaheadUser")


@_attrs_define
class TypeaheadUser:
    """A short profile from the typeahead of X. X sends no counts, no bio and no creation date there; get
    the full profile with `/v1/users/{handle}`.

        Attributes:
            id (str):  Example: 44196397.
            handle (str):  Example: elonmusk.
            name (str):
            avatar_url (str):
            verified (bool): The blue check or the old verification
            protected (bool):
            location (str): Empty when the account gives none.
            collected_at (datetime.datetime): When we read this list from X. A list from cache keeps the time of its own
                read. Example: 2026-12-01T17:31:36Z.
    """

    id: str
    handle: str
    name: str
    avatar_url: str
    verified: bool
    protected: bool
    location: str
    collected_at: datetime.datetime
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        id = self.id

        handle = self.handle

        name = self.name

        avatar_url = self.avatar_url

        verified = self.verified

        protected = self.protected

        location = self.location

        collected_at = self.collected_at.isoformat()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "id": id,
                "handle": handle,
                "name": name,
                "avatar_url": avatar_url,
                "verified": verified,
                "protected": protected,
                "location": location,
                "collected_at": collected_at,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        id = d.pop("id")

        handle = d.pop("handle")

        name = d.pop("name")

        avatar_url = d.pop("avatar_url")

        verified = d.pop("verified")

        protected = d.pop("protected")

        location = d.pop("location")

        collected_at = datetime.datetime.fromisoformat(d.pop("collected_at"))

        typeahead_user = cls(
            id=id,
            handle=handle,
            name=name,
            avatar_url=avatar_url,
            verified=verified,
            protected=protected,
            location=location,
            collected_at=collected_at,
        )

        typeahead_user.additional_properties = d
        return typeahead_user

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
