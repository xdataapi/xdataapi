from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="MediaVariant")


@_attrs_define
class MediaVariant:
    """
    Attributes:
        content_type (str): `video/mp4`, or `application/x-mpegURL` for the HLS stream. Example: video/mp4.
        url (str):
        bitrate (int | Unset): Bits per second. Absent when X sends none Example: 2176000.
    """

    content_type: str
    url: str
    bitrate: int | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        content_type = self.content_type

        url = self.url

        bitrate = self.bitrate

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "content_type": content_type,
                "url": url,
            }
        )
        if bitrate is not UNSET:
            field_dict["bitrate"] = bitrate

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        content_type = d.pop("content_type")

        url = d.pop("url")

        bitrate = d.pop("bitrate", UNSET)

        media_variant = cls(
            content_type=content_type,
            url=url,
            bitrate=bitrate,
        )

        media_variant.additional_properties = d
        return media_variant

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
