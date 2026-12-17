from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.user_parody_label import UserParodyLabel
from ..models.user_verified_type import UserVerifiedType
from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.user_affiliation import UserAffiliation


T = TypeVar("T", bound="User")


@_attrs_define
class User:
    """
    Attributes:
        id (str):  Example: 783214.
        handle (str):  Example: X.
        name (str):
        followers (int):
        following (int):
        tweets (int):
        created_at (datetime.datetime):
        collected_at (datetime.datetime): When we read this profile from X: UTC, whole seconds. The counts and the texts
            are those of that
            moment. A profile from cache (`"cache": "hit"`) keeps the time of its own read; `fresh=true`
            gives a new read and a new time.
             Example: 2026-11-30T08:55:12Z.
        bio (str | Unset):
        location (str | Unset):
        url (str | Unset):
        avatar_url (str | Unset):
        banner_url (str | Unset):
        verified (bool | Unset):
        protected (bool | Unset):
        withheld (bool | Unset): `true`: X put its own notice in place of the profile text. `name` and `avatar_url` are
            empty, and
            `bio` is the notice of X ("@handle is temporarily unavailable because it violates the X ...
            policy."), not the words of the owner. The counts and `created_at` are those of the account.
            `false` when X withholds the account only in some countries: see `withheld_in_countries`.
        withheld_in_countries (list[str] | Unset): The countries (two-letter ISO 3166-1 codes, as X sends them) where X
            withholds the account in
            response to a legal demand. Outside these countries the profile and the tweets are visible, so
            `withheld` is `false`. X puts its notice in place of the profile text for every reader, also
            outside these countries: `bio` is the notice of X ("@handle has been withheld in TR in response to
            a legal demand. Learn more."), not the words of the owner. Absent when X sends no list.
             Example: ['TR'].
        age_restricted (bool | Unset): Only on a profile from `/v1/users/{handle}`, `/v1/users/id/{id}` and
            `/v1/users/batch`. `true`: X
            hides the account from a logged-out reader as age-restricted, and we read the profile with a
            logged-in session. `false`: a logged-out reader gets the profile. Absent on a user in a list, in
            search results or on a tweet: there X does not say it.
        likes (int | Unset):
        listed (int | Unset): The number of lists that hold the account. Absent when X does not send it, and X does not
            send it
            in its profile data since 2026: so this field is absent on most profiles.
        media_count (int | Unset): The number of the account's tweets with a photo or a video. Absent when X does not
            send it.
        pinned_tweet_ids (list[str] | Unset):
        verified_type (UserVerifiedType | Unset): The kind of check mark, as in the X API v2: `business` (gold),
            `government` (grey), `blue`, `none`.
        professional_type (str | Unset): `Business` or `Creator` for a professional account. Example: Business.
        professional_categories (list[str] | Unset):  Example: ['Technology Company'].
        affiliation (UserAffiliation | Unset): The badge of the organization that the account belongs to, shown next to
            its name.
        profile_image_shape (str | Unset): `Circle`, `Square` (organizations) or `Hexagon`. Example: Square.
        possibly_sensitive (bool | Unset): X marks the account's media as possibly sensitive.
        parody_label (UserParodyLabel | Unset): Absent when the account has no such label.
    """

    id: str
    handle: str
    name: str
    followers: int
    following: int
    tweets: int
    created_at: datetime.datetime
    collected_at: datetime.datetime
    bio: str | Unset = UNSET
    location: str | Unset = UNSET
    url: str | Unset = UNSET
    avatar_url: str | Unset = UNSET
    banner_url: str | Unset = UNSET
    verified: bool | Unset = UNSET
    protected: bool | Unset = UNSET
    withheld: bool | Unset = UNSET
    withheld_in_countries: list[str] | Unset = UNSET
    age_restricted: bool | Unset = UNSET
    likes: int | Unset = UNSET
    listed: int | Unset = UNSET
    media_count: int | Unset = UNSET
    pinned_tweet_ids: list[str] | Unset = UNSET
    verified_type: UserVerifiedType | Unset = UNSET
    professional_type: str | Unset = UNSET
    professional_categories: list[str] | Unset = UNSET
    affiliation: UserAffiliation | Unset = UNSET
    profile_image_shape: str | Unset = UNSET
    possibly_sensitive: bool | Unset = UNSET
    parody_label: UserParodyLabel | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        id = self.id

        handle = self.handle

        name = self.name

        followers = self.followers

        following = self.following

        tweets = self.tweets

        created_at = self.created_at.isoformat()

        collected_at = self.collected_at.isoformat()

        bio = self.bio

        location = self.location

        url = self.url

        avatar_url = self.avatar_url

        banner_url = self.banner_url

        verified = self.verified

        protected = self.protected

        withheld = self.withheld

        withheld_in_countries: list[str] | Unset = UNSET
        if not isinstance(self.withheld_in_countries, Unset):
            withheld_in_countries = self.withheld_in_countries

        age_restricted = self.age_restricted

        likes = self.likes

        listed = self.listed

        media_count = self.media_count

        pinned_tweet_ids: list[str] | Unset = UNSET
        if not isinstance(self.pinned_tweet_ids, Unset):
            pinned_tweet_ids = self.pinned_tweet_ids

        verified_type: str | Unset = UNSET
        if not isinstance(self.verified_type, Unset):
            verified_type = self.verified_type.value

        professional_type = self.professional_type

        professional_categories: list[str] | Unset = UNSET
        if not isinstance(self.professional_categories, Unset):
            professional_categories = self.professional_categories

        affiliation: dict[str, Any] | Unset = UNSET
        if not isinstance(self.affiliation, Unset):
            affiliation = self.affiliation.to_dict()

        profile_image_shape = self.profile_image_shape

        possibly_sensitive = self.possibly_sensitive

        parody_label: str | Unset = UNSET
        if not isinstance(self.parody_label, Unset):
            parody_label = self.parody_label.value

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "id": id,
                "handle": handle,
                "name": name,
                "followers": followers,
                "following": following,
                "tweets": tweets,
                "created_at": created_at,
                "collected_at": collected_at,
            }
        )
        if bio is not UNSET:
            field_dict["bio"] = bio
        if location is not UNSET:
            field_dict["location"] = location
        if url is not UNSET:
            field_dict["url"] = url
        if avatar_url is not UNSET:
            field_dict["avatar_url"] = avatar_url
        if banner_url is not UNSET:
            field_dict["banner_url"] = banner_url
        if verified is not UNSET:
            field_dict["verified"] = verified
        if protected is not UNSET:
            field_dict["protected"] = protected
        if withheld is not UNSET:
            field_dict["withheld"] = withheld
        if withheld_in_countries is not UNSET:
            field_dict["withheld_in_countries"] = withheld_in_countries
        if age_restricted is not UNSET:
            field_dict["age_restricted"] = age_restricted
        if likes is not UNSET:
            field_dict["likes"] = likes
        if listed is not UNSET:
            field_dict["listed"] = listed
        if media_count is not UNSET:
            field_dict["media_count"] = media_count
        if pinned_tweet_ids is not UNSET:
            field_dict["pinned_tweet_ids"] = pinned_tweet_ids
        if verified_type is not UNSET:
            field_dict["verified_type"] = verified_type
        if professional_type is not UNSET:
            field_dict["professional_type"] = professional_type
        if professional_categories is not UNSET:
            field_dict["professional_categories"] = professional_categories
        if affiliation is not UNSET:
            field_dict["affiliation"] = affiliation
        if profile_image_shape is not UNSET:
            field_dict["profile_image_shape"] = profile_image_shape
        if possibly_sensitive is not UNSET:
            field_dict["possibly_sensitive"] = possibly_sensitive
        if parody_label is not UNSET:
            field_dict["parody_label"] = parody_label

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.user_affiliation import UserAffiliation  # noqa: PLC0415

        d = dict(src_dict)
        id = d.pop("id")

        handle = d.pop("handle")

        name = d.pop("name")

        followers = d.pop("followers")

        following = d.pop("following")

        tweets = d.pop("tweets")

        created_at = datetime.datetime.fromisoformat(d.pop("created_at"))

        collected_at = datetime.datetime.fromisoformat(d.pop("collected_at"))

        bio = d.pop("bio", UNSET)

        location = d.pop("location", UNSET)

        url = d.pop("url", UNSET)

        avatar_url = d.pop("avatar_url", UNSET)

        banner_url = d.pop("banner_url", UNSET)

        verified = d.pop("verified", UNSET)

        protected = d.pop("protected", UNSET)

        withheld = d.pop("withheld", UNSET)

        withheld_in_countries = cast(list[str], d.pop("withheld_in_countries", UNSET))

        age_restricted = d.pop("age_restricted", UNSET)

        likes = d.pop("likes", UNSET)

        listed = d.pop("listed", UNSET)

        media_count = d.pop("media_count", UNSET)

        pinned_tweet_ids = cast(list[str], d.pop("pinned_tweet_ids", UNSET))

        _verified_type = d.pop("verified_type", UNSET)
        verified_type: UserVerifiedType | Unset
        if isinstance(_verified_type, Unset):
            verified_type = UNSET
        else:
            verified_type = UserVerifiedType(_verified_type)

        professional_type = d.pop("professional_type", UNSET)

        professional_categories = cast(list[str], d.pop("professional_categories", UNSET))

        _affiliation = d.pop("affiliation", UNSET)
        affiliation: UserAffiliation | Unset
        if isinstance(_affiliation, Unset):
            affiliation = UNSET
        else:
            affiliation = UserAffiliation.from_dict(_affiliation)

        profile_image_shape = d.pop("profile_image_shape", UNSET)

        possibly_sensitive = d.pop("possibly_sensitive", UNSET)

        _parody_label = d.pop("parody_label", UNSET)
        parody_label: UserParodyLabel | Unset
        if isinstance(_parody_label, Unset):
            parody_label = UNSET
        else:
            parody_label = UserParodyLabel(_parody_label)

        user = cls(
            id=id,
            handle=handle,
            name=name,
            followers=followers,
            following=following,
            tweets=tweets,
            created_at=created_at,
            collected_at=collected_at,
            bio=bio,
            location=location,
            url=url,
            avatar_url=avatar_url,
            banner_url=banner_url,
            verified=verified,
            protected=protected,
            withheld=withheld,
            withheld_in_countries=withheld_in_countries,
            age_restricted=age_restricted,
            likes=likes,
            listed=listed,
            media_count=media_count,
            pinned_tweet_ids=pinned_tweet_ids,
            verified_type=verified_type,
            professional_type=professional_type,
            professional_categories=professional_categories,
            affiliation=affiliation,
            profile_image_shape=profile_image_shape,
            possibly_sensitive=possibly_sensitive,
            parody_label=parody_label,
        )

        user.additional_properties = d
        return user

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
