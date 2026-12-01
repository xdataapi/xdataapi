from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.media_type import MediaType
from ..types import UNSET, Unset

T = TypeVar("T", bound="Media")


@_attrs_define
class Media:
    """
    Attributes:
        type_ (MediaType | Unset):
        url (str | Unset): The image for a photo. The MP4 file with the highest bitrate for a video or a GIF.
        width (int | Unset):
        height (int | Unset):
        preview_image_url (str | Unset): The still image of a video or a GIF. Absent for a photo.
        duration_ms (int | Unset): The length of a video in milliseconds. Absent for a photo and a GIF.
    """

    type_: MediaType | Unset = UNSET
    url: str | Unset = UNSET
    width: int | Unset = UNSET
    height: int | Unset = UNSET
    preview_image_url: str | Unset = UNSET
    duration_ms: int | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        type_: str | Unset = UNSET
        if not isinstance(self.type_, Unset):
            type_ = self.type_.value

        url = self.url

        width = self.width

        height = self.height

        preview_image_url = self.preview_image_url

        duration_ms = self.duration_ms

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if type_ is not UNSET:
            field_dict["type"] = type_
        if url is not UNSET:
            field_dict["url"] = url
        if width is not UNSET:
            field_dict["width"] = width
        if height is not UNSET:
            field_dict["height"] = height
        if preview_image_url is not UNSET:
            field_dict["preview_image_url"] = preview_image_url
        if duration_ms is not UNSET:
            field_dict["duration_ms"] = duration_ms

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        _type_ = d.pop("type", UNSET)
        type_: MediaType | Unset
        if isinstance(_type_, Unset):
            type_ = UNSET
        else:
            type_ = MediaType(_type_)

        url = d.pop("url", UNSET)

        width = d.pop("width", UNSET)

        height = d.pop("height", UNSET)

        preview_image_url = d.pop("preview_image_url", UNSET)

        duration_ms = d.pop("duration_ms", UNSET)

        media = cls(
            type_=type_,
            url=url,
            width=width,
            height=height,
            preview_image_url=preview_image_url,
            duration_ms=duration_ms,
        )

        media.additional_properties = d
        return media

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
