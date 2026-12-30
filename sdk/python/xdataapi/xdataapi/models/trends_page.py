from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar
from uuid import UUID

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.meta_cache import MetaCache
from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.trend import Trend
    from ..models.trend_location import TrendLocation


T = TypeVar("T", bound="TrendsPage")


@_attrs_define
class TrendsPage:
    """
    Attributes:
        items (int): Objects returned.
        credits_charged (float):  Example: 20.
        balance_remaining (float):  Example: 79980.
        cache (MetaCache): `miss`: read from X, normal price. `hit`: from cache, half price. `bypass`: `fresh=true`
            skipped a cached copy, 2x. A page that has cached and new items is `miss` (or `bypass`), and each item costs the
            price of its own source; `hit` means all of it came from cache.
        request_id (UUID):
        data (list[Trend]):
        location (TrendLocation): A place that X has a trends list for.
        collected_at (datetime.datetime): When we read this list from X. A list from cache keeps the time of its own
            read. Example: 2026-12-29T22:50:01Z.
        next_cursor (str | Unset):
    """

    items: int
    credits_charged: float
    balance_remaining: float
    cache: MetaCache
    request_id: UUID
    data: list[Trend]
    location: TrendLocation
    collected_at: datetime.datetime
    next_cursor: str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        items = self.items

        credits_charged = self.credits_charged

        balance_remaining = self.balance_remaining

        cache = self.cache.value

        request_id = str(self.request_id)

        data = []
        for data_item_data in self.data:
            data_item = data_item_data.to_dict()
            data.append(data_item)

        location = self.location.to_dict()

        collected_at = self.collected_at.isoformat()

        next_cursor = self.next_cursor

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "items": items,
                "credits_charged": credits_charged,
                "balance_remaining": balance_remaining,
                "cache": cache,
                "request_id": request_id,
                "data": data,
                "location": location,
                "collected_at": collected_at,
            }
        )
        if next_cursor is not UNSET:
            field_dict["next_cursor"] = next_cursor

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.trend import Trend  # noqa: PLC0415
        from ..models.trend_location import TrendLocation  # noqa: PLC0415

        d = dict(src_dict)
        items = d.pop("items")

        credits_charged = d.pop("credits_charged")

        balance_remaining = d.pop("balance_remaining")

        cache = MetaCache(d.pop("cache"))

        request_id = UUID(d.pop("request_id"))

        data = []
        _data = d.pop("data")
        for data_item_data in _data:
            data_item = Trend.from_dict(data_item_data)

            data.append(data_item)

        location = TrendLocation.from_dict(d.pop("location"))

        collected_at = datetime.datetime.fromisoformat(d.pop("collected_at"))

        next_cursor = d.pop("next_cursor", UNSET)

        trends_page = cls(
            items=items,
            credits_charged=credits_charged,
            balance_remaining=balance_remaining,
            cache=cache,
            request_id=request_id,
            data=data,
            location=location,
            collected_at=collected_at,
            next_cursor=next_cursor,
        )

        trends_page.additional_properties = d
        return trends_page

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
