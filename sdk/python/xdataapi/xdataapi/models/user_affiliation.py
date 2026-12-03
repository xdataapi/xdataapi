from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="UserAffiliation")


@_attrs_define
class UserAffiliation:
    """The badge of the organization that the account belongs to, shown next to its name.

    Attributes:
        description (str):  Example: The Office of Barack and Michelle Obama.
        url (str | Unset):
        badge_url (str | Unset):
    """

    description: str
    url: str | Unset = UNSET
    badge_url: str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        description = self.description

        url = self.url

        badge_url = self.badge_url

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "description": description,
            }
        )
        if url is not UNSET:
            field_dict["url"] = url
        if badge_url is not UNSET:
            field_dict["badge_url"] = badge_url

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        description = d.pop("description")

        url = d.pop("url", UNSET)

        badge_url = d.pop("badge_url", UNSET)

        user_affiliation = cls(
            description=description,
            url=url,
            badge_url=badge_url,
        )

        user_affiliation.additional_properties = d
        return user_affiliation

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
