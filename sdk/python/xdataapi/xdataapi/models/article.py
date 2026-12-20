from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="Article")


@_attrs_define
class Article:
    """An X Article (a long post with a title) as a timeline shows it: the title, the start of the text and
    the cover image. The full text is not included.

        Attributes:
            id (str):  Example: 2134417713934331906.
            url (str):  Example: https://x.com/i/article/2134417713934331906.
            title (str | Unset):  Example: Tesla in Texas.
            preview_text (str | Unset): The start of the text of the article
            cover_image_url (str | Unset):  Example: https://pbs.twimg.com/media/HZ79u01WUAAgp00.jpg.
            published_at (datetime.datetime | Unset): When the article was first published.
            updated_at (datetime.datetime | Unset): When the article was last changed.
    """

    id: str
    url: str
    title: str | Unset = UNSET
    preview_text: str | Unset = UNSET
    cover_image_url: str | Unset = UNSET
    published_at: datetime.datetime | Unset = UNSET
    updated_at: datetime.datetime | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        id = self.id

        url = self.url

        title = self.title

        preview_text = self.preview_text

        cover_image_url = self.cover_image_url

        published_at: str | Unset = UNSET
        if not isinstance(self.published_at, Unset):
            published_at = self.published_at.isoformat()

        updated_at: str | Unset = UNSET
        if not isinstance(self.updated_at, Unset):
            updated_at = self.updated_at.isoformat()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "id": id,
                "url": url,
            }
        )
        if title is not UNSET:
            field_dict["title"] = title
        if preview_text is not UNSET:
            field_dict["preview_text"] = preview_text
        if cover_image_url is not UNSET:
            field_dict["cover_image_url"] = cover_image_url
        if published_at is not UNSET:
            field_dict["published_at"] = published_at
        if updated_at is not UNSET:
            field_dict["updated_at"] = updated_at

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        id = d.pop("id")

        url = d.pop("url")

        title = d.pop("title", UNSET)

        preview_text = d.pop("preview_text", UNSET)

        cover_image_url = d.pop("cover_image_url", UNSET)

        _published_at = d.pop("published_at", UNSET)
        published_at: datetime.datetime | Unset
        if isinstance(_published_at, Unset):
            published_at = UNSET
        else:
            published_at = datetime.datetime.fromisoformat(_published_at)

        _updated_at = d.pop("updated_at", UNSET)
        updated_at: datetime.datetime | Unset
        if isinstance(_updated_at, Unset):
            updated_at = UNSET
        else:
            updated_at = datetime.datetime.fromisoformat(_updated_at)

        article = cls(
            id=id,
            url=url,
            title=title,
            preview_text=preview_text,
            cover_image_url=cover_image_url,
            published_at=published_at,
            updated_at=updated_at,
        )

        article.additional_properties = d
        return article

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
