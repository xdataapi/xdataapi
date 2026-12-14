from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="GetUsersTweetsBody")


@_attrs_define
class GetUsersTweetsBody:
    """
    Attributes:
        ids (list[str]):  Example: ['783214', '813286'].
        count (int | Unset): Tweets for each user. Default: 3.
        replies (bool | Unset): true: the tweets and the replies of each user (the Replies tab). Only tweets by the
            user. Default: False.
    """

    ids: list[str]
    count: int | Unset = 3
    replies: bool | Unset = False
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        ids = self.ids

        count = self.count

        replies = self.replies

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "ids": ids,
            }
        )
        if count is not UNSET:
            field_dict["count"] = count
        if replies is not UNSET:
            field_dict["replies"] = replies

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        ids = cast(list[str], d.pop("ids"))

        count = d.pop("count", UNSET)

        replies = d.pop("replies", UNSET)

        get_users_tweets_body = cls(
            ids=ids,
            count=count,
            replies=replies,
        )

        get_users_tweets_body.additional_properties = d
        return get_users_tweets_body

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
