from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="Card")


@_attrs_define
class Card:
    """
    Attributes:
        type_ (str): The kind of preview, as X names it: `summary`, `summary_large_image`, `player`, `unified_card` ...
            Example: summary_large_image.
        url (str | Unset): The page that the preview opens
        title (str | Unset):
        description (str | Unset):
        domain (str | Unset):  Example: www.example.com.
        image_url (str | Unset): The largest image of the preview.
    """

    type_: str
    url: str | Unset = UNSET
    title: str | Unset = UNSET
    description: str | Unset = UNSET
    domain: str | Unset = UNSET
    image_url: str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        type_ = self.type_

        url = self.url

        title = self.title

        description = self.description

        domain = self.domain

        image_url = self.image_url

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "type": type_,
            }
        )
        if url is not UNSET:
            field_dict["url"] = url
        if title is not UNSET:
            field_dict["title"] = title
        if description is not UNSET:
            field_dict["description"] = description
        if domain is not UNSET:
            field_dict["domain"] = domain
        if image_url is not UNSET:
            field_dict["image_url"] = image_url

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        type_ = d.pop("type")

        url = d.pop("url", UNSET)

        title = d.pop("title", UNSET)

        description = d.pop("description", UNSET)

        domain = d.pop("domain", UNSET)

        image_url = d.pop("image_url", UNSET)

        card = cls(
            type_=type_,
            url=url,
            title=title,
            description=description,
            domain=domain,
            image_url=image_url,
        )

        card.additional_properties = d
        return card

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
