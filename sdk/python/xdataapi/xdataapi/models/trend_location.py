from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.trend_location_type import TrendLocationType
from ..types import UNSET, Unset

T = TypeVar("T", bound="TrendLocation")


@_attrs_define
class TrendLocation:
    """A place that X has a trends list for.

    Attributes:
        woeid (int): The id of the place: a WOEID (Where On Earth ID). 1 is the whole world. Example: 23424923.
        name (str):  Example: Poland.
        type_ (TrendLocationType):
        country (str | Unset): Not there for the whole world. Example: Poland.
        country_code (str | Unset): Two letters, ISO 3166-1. Not there for the whole world. Example: PL.
    """

    woeid: int
    name: str
    type_: TrendLocationType
    country: str | Unset = UNSET
    country_code: str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        woeid = self.woeid

        name = self.name

        type_ = self.type_.value

        country = self.country

        country_code = self.country_code

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "woeid": woeid,
                "name": name,
                "type": type_,
            }
        )
        if country is not UNSET:
            field_dict["country"] = country
        if country_code is not UNSET:
            field_dict["country_code"] = country_code

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        woeid = d.pop("woeid")

        name = d.pop("name")

        type_ = TrendLocationType(d.pop("type"))

        country = d.pop("country", UNSET)

        country_code = d.pop("country_code", UNSET)

        trend_location = cls(
            woeid=woeid,
            name=name,
            type_=type_,
            country=country,
            country_code=country_code,
        )

        trend_location.additional_properties = d
        return trend_location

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
