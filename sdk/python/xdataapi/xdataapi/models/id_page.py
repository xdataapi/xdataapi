from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import Any, TypeVar, cast
from uuid import UUID

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.meta_cache import MetaCache
from ..types import UNSET, Unset

T = TypeVar("T", bound="IdPage")


@_attrs_define
class IdPage:
    """
    Attributes:
        items (int): Objects returned.
        credits_charged (float):  Example: 20.
        balance_remaining (float):  Example: 79980.
        cache (MetaCache): `miss`: read from X, normal price. `hit`: from cache, half price. `bypass`: `fresh=true`
            skipped a cached copy, 2x. A page that has cached and new items is `miss` (or `bypass`), and each item costs the
            price of its own source; `hit` means all of it came from cache.
        request_id (UUID):
        next_cursor (str | Unset):
        data (list[str] | Unset): Numeric user ids as strings.
        collected_at (datetime.datetime | Unset): When we read these ids from X: UTC, whole seconds. An id is a string
            and cannot carry the
            time, so it is here, one time for the response. A response can hold ids of more than one
            read of X, and of cached pages; this is the oldest of their times, so each id was read at
            this time or later. Not there when `data` is empty.
             Example: 2026-11-30T08:55:12Z.
    """

    items: int
    credits_charged: float
    balance_remaining: float
    cache: MetaCache
    request_id: UUID
    next_cursor: str | Unset = UNSET
    data: list[str] | Unset = UNSET
    collected_at: datetime.datetime | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        items = self.items

        credits_charged = self.credits_charged

        balance_remaining = self.balance_remaining

        cache = self.cache.value

        request_id = str(self.request_id)

        next_cursor = self.next_cursor

        data: list[str] | Unset = UNSET
        if not isinstance(self.data, Unset):
            data = self.data

        collected_at: str | Unset = UNSET
        if not isinstance(self.collected_at, Unset):
            collected_at = self.collected_at.isoformat()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "items": items,
                "credits_charged": credits_charged,
                "balance_remaining": balance_remaining,
                "cache": cache,
                "request_id": request_id,
            }
        )
        if next_cursor is not UNSET:
            field_dict["next_cursor"] = next_cursor
        if data is not UNSET:
            field_dict["data"] = data
        if collected_at is not UNSET:
            field_dict["collected_at"] = collected_at

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        items = d.pop("items")

        credits_charged = d.pop("credits_charged")

        balance_remaining = d.pop("balance_remaining")

        cache = MetaCache(d.pop("cache"))

        request_id = UUID(d.pop("request_id"))

        next_cursor = d.pop("next_cursor", UNSET)

        data = cast(list[str], d.pop("data", UNSET))

        _collected_at = d.pop("collected_at", UNSET)
        collected_at: datetime.datetime | Unset
        if isinstance(_collected_at, Unset):
            collected_at = UNSET
        else:
            collected_at = datetime.datetime.fromisoformat(_collected_at)

        id_page = cls(
            items=items,
            credits_charged=credits_charged,
            balance_remaining=balance_remaining,
            cache=cache,
            request_id=request_id,
            next_cursor=next_cursor,
            data=data,
            collected_at=collected_at,
        )

        id_page.additional_properties = d
        return id_page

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
