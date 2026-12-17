from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.media_type import MediaType
from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.media_variant import MediaVariant


T = TypeVar("T", bound="Media")


@_attrs_define
class Media:
    """
    Attributes:
        id (str | Unset): The id of the media item on X. Example: 2122748623834296321.
        type_ (MediaType | Unset):
        url (str | Unset): The image for a photo. The MP4 file with the highest bitrate for a video or a GIF.
        width (int | Unset):
        height (int | Unset):
        preview_image_url (str | Unset): The still image of a video or a GIF. Absent for a photo.
        duration_ms (int | Unset): The length of a video in milliseconds. Absent for a photo and a GIF.
        alt_text (str | Unset): The text that the author set for the image. Absent when the author set none.
        variants (list[MediaVariant] | Unset): All the files of a video or a GIF, in the order of X. Absent for a photo.
    """

    id: str | Unset = UNSET
    type_: MediaType | Unset = UNSET
    url: str | Unset = UNSET
    width: int | Unset = UNSET
    height: int | Unset = UNSET
    preview_image_url: str | Unset = UNSET
    duration_ms: int | Unset = UNSET
    alt_text: str | Unset = UNSET
    variants: list[MediaVariant] | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        id = self.id

        type_: str | Unset = UNSET
        if not isinstance(self.type_, Unset):
            type_ = self.type_.value

        url = self.url

        width = self.width

        height = self.height

        preview_image_url = self.preview_image_url

        duration_ms = self.duration_ms

        alt_text = self.alt_text

        variants: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.variants, Unset):
            variants = []
            for variants_item_data in self.variants:
                variants_item = variants_item_data.to_dict()
                variants.append(variants_item)

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if id is not UNSET:
            field_dict["id"] = id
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
        if alt_text is not UNSET:
            field_dict["alt_text"] = alt_text
        if variants is not UNSET:
            field_dict["variants"] = variants

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.media_variant import MediaVariant  # noqa: PLC0415

        d = dict(src_dict)
        id = d.pop("id", UNSET)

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

        alt_text = d.pop("alt_text", UNSET)

        _variants = d.pop("variants", UNSET)
        variants: list[MediaVariant] | Unset = UNSET
        if _variants is not UNSET:
            variants = []
            for variants_item_data in _variants:
                variants_item = MediaVariant.from_dict(variants_item_data)

                variants.append(variants_item)

        media = cls(
            id=id,
            type_=type_,
            url=url,
            width=width,
            height=height,
            preview_image_url=preview_image_url,
            duration_ms=duration_ms,
            alt_text=alt_text,
            variants=variants,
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
