from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="Trend")


@_attrs_define
class Trend:
    """
    Attributes:
        rank (int): The place in the list, from 1. Example: 1.
        name (str):  Example: Champions League.
        query (str): The search for this trend. Send it as `q` to `/v1/tweets/search` to get the tweets. A name with a
            space is in quotes. Example: "Champions League".
        url (str): The same search on x.com. Example: https://x.com/search?q=%22Champions+League%22.
        tweet_volume (int | Unset): Tweets of the last 24 hours, as X counts them. Not there when X gives no number; it
            gives one to large trends only. Example: 118650.
    """

    rank: int
    name: str
    query: str
    url: str
    tweet_volume: int | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        rank = self.rank

        name = self.name

        query = self.query

        url = self.url

        tweet_volume = self.tweet_volume

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "rank": rank,
                "name": name,
                "query": query,
                "url": url,
            }
        )
        if tweet_volume is not UNSET:
            field_dict["tweet_volume"] = tweet_volume

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        rank = d.pop("rank")

        name = d.pop("name")

        query = d.pop("query")

        url = d.pop("url")

        tweet_volume = d.pop("tweet_volume", UNSET)

        trend = cls(
            rank=rank,
            name=name,
            query=query,
            url=url,
            tweet_volume=tweet_volume,
        )

        trend.additional_properties = d
        return trend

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
