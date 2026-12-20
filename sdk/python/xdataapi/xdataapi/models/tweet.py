from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.article import Article
    from ..models.card import Card
    from ..models.media import Media
    from ..models.mentioned_user import MentionedUser
    from ..models.poll import Poll
    from ..models.tweet_edit_controls import TweetEditControls
    from ..models.user import User


T = TypeVar("T", bound="Tweet")


@_attrs_define
class Tweet:
    """
    Attributes:
        id (str):  Example: 20.
        text (str): The full text, also of a long tweet (more than 280 characters). `urls`, `hashtags` and `mentions`
            cover all of it.
        created_at (datetime.datetime): When the tweet was posted.
        collected_at (datetime.datetime): When we read this tweet from X: UTC, whole seconds. The counts (`likes`,
            `views` ...) are those of
            that moment, and the tweet was there at that moment. A tweet from cache (`"cache": "hit"`) keeps
            the time of its own read, so the tweets of one page can have different times; `fresh=true` gives
            a new read and a new time. The `author` has its own `collected_at`, the same as that of the tweet.
             Example: 2026-11-30T08:55:12Z.
        author_id (str):
        url (str | Unset): The link to the tweet on x.com. `https://x.com/i/status/<id>` when X sent no author. Example:
            https://x.com/XDevelopers/status/1861105012745720075.
        lang (str | Unset):
        author (User | Unset):
        conversation_id (str | Unset):
        in_reply_to_id (str | Unset):
        in_reply_to_user_id (str | Unset):
        in_reply_to_handle (str | Unset): The handle of the account of `in_reply_to_user_id`. Absent when the tweet is
            no reply. Example: X.
        quoted_id (str | Unset):
        quoted_tweet (Tweet | Unset):
        retweeted_id (str | Unset):
        retweeted_tweet (Tweet | Unset):
        replies (int | Unset):
        retweets (int | Unset):
        likes (int | Unset):
        quotes (int | Unset):
        bookmarks (int | Unset):
        views (int | Unset):
        media (list[Media] | Unset):
        urls (list[str] | Unset):
        hashtags (list[str] | Unset):
        cashtags (list[str] | Unset): The cashtags of the tweet without the `$`, in the order of the text. Example:
            ['TSLA', 'BTC'].
        mentions (list[str] | Unset):
        mentioned_users (list[MentionedUser] | Unset): The mentioned accounts with their ids, in the order of
            `mentions`. `mentions` stays a list of handles.
        is_retweet (bool | Unset):
        is_quote (bool | Unset):
        is_reply (bool | Unset):
        source (str | Unset):
        is_pinned (bool | Unset): `true` for the pinned tweet of a user timeline. Absent elsewhere: search and threads
            do not say what is pinned.
        possibly_sensitive (bool | Unset): X's mark on a tweet with a link or media that may be sensitive. X sends it
            only for such tweets.
        display_text_range (list[int] | Unset): Start and end, in characters, of the part of `text` that X shows (it
            leaves out the leading @mentions of a reply and a trailing media link).
        edit_history_tweet_ids (list[str] | Unset): The ids of each version of the tweet, oldest first, as in the X API
            v2. One id means the tweet was not edited.
        edit_controls (TweetEditControls | Unset): Whether the tweet can still be edited, as in the X API v2.
        poll (Poll | Unset):
        card (Card | Unset):
        article (Article | Unset): An X Article (a long post with a title) as a timeline shows it: the title, the start
            of the text and
            the cover image. The full text is not included.
    """

    id: str
    text: str
    created_at: datetime.datetime
    collected_at: datetime.datetime
    author_id: str
    url: str | Unset = UNSET
    lang: str | Unset = UNSET
    author: User | Unset = UNSET
    conversation_id: str | Unset = UNSET
    in_reply_to_id: str | Unset = UNSET
    in_reply_to_user_id: str | Unset = UNSET
    in_reply_to_handle: str | Unset = UNSET
    quoted_id: str | Unset = UNSET
    quoted_tweet: Tweet | Unset = UNSET
    retweeted_id: str | Unset = UNSET
    retweeted_tweet: Tweet | Unset = UNSET
    replies: int | Unset = UNSET
    retweets: int | Unset = UNSET
    likes: int | Unset = UNSET
    quotes: int | Unset = UNSET
    bookmarks: int | Unset = UNSET
    views: int | Unset = UNSET
    media: list[Media] | Unset = UNSET
    urls: list[str] | Unset = UNSET
    hashtags: list[str] | Unset = UNSET
    cashtags: list[str] | Unset = UNSET
    mentions: list[str] | Unset = UNSET
    mentioned_users: list[MentionedUser] | Unset = UNSET
    is_retweet: bool | Unset = UNSET
    is_quote: bool | Unset = UNSET
    is_reply: bool | Unset = UNSET
    source: str | Unset = UNSET
    is_pinned: bool | Unset = UNSET
    possibly_sensitive: bool | Unset = UNSET
    display_text_range: list[int] | Unset = UNSET
    edit_history_tweet_ids: list[str] | Unset = UNSET
    edit_controls: TweetEditControls | Unset = UNSET
    poll: Poll | Unset = UNSET
    card: Card | Unset = UNSET
    article: Article | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        id = self.id

        text = self.text

        created_at = self.created_at.isoformat()

        collected_at = self.collected_at.isoformat()

        author_id = self.author_id

        url = self.url

        lang = self.lang

        author: dict[str, Any] | Unset = UNSET
        if not isinstance(self.author, Unset):
            author = self.author.to_dict()

        conversation_id = self.conversation_id

        in_reply_to_id = self.in_reply_to_id

        in_reply_to_user_id = self.in_reply_to_user_id

        in_reply_to_handle = self.in_reply_to_handle

        quoted_id = self.quoted_id

        quoted_tweet: dict[str, Any] | Unset = UNSET
        if not isinstance(self.quoted_tweet, Unset):
            quoted_tweet = self.quoted_tweet.to_dict()

        retweeted_id = self.retweeted_id

        retweeted_tweet: dict[str, Any] | Unset = UNSET
        if not isinstance(self.retweeted_tweet, Unset):
            retweeted_tweet = self.retweeted_tweet.to_dict()

        replies = self.replies

        retweets = self.retweets

        likes = self.likes

        quotes = self.quotes

        bookmarks = self.bookmarks

        views = self.views

        media: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.media, Unset):
            media = []
            for media_item_data in self.media:
                media_item = media_item_data.to_dict()
                media.append(media_item)

        urls: list[str] | Unset = UNSET
        if not isinstance(self.urls, Unset):
            urls = self.urls

        hashtags: list[str] | Unset = UNSET
        if not isinstance(self.hashtags, Unset):
            hashtags = self.hashtags

        cashtags: list[str] | Unset = UNSET
        if not isinstance(self.cashtags, Unset):
            cashtags = self.cashtags

        mentions: list[str] | Unset = UNSET
        if not isinstance(self.mentions, Unset):
            mentions = self.mentions

        mentioned_users: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.mentioned_users, Unset):
            mentioned_users = []
            for mentioned_users_item_data in self.mentioned_users:
                mentioned_users_item = mentioned_users_item_data.to_dict()
                mentioned_users.append(mentioned_users_item)

        is_retweet = self.is_retweet

        is_quote = self.is_quote

        is_reply = self.is_reply

        source = self.source

        is_pinned = self.is_pinned

        possibly_sensitive = self.possibly_sensitive

        display_text_range: list[int] | Unset = UNSET
        if not isinstance(self.display_text_range, Unset):
            display_text_range = self.display_text_range

        edit_history_tweet_ids: list[str] | Unset = UNSET
        if not isinstance(self.edit_history_tweet_ids, Unset):
            edit_history_tweet_ids = self.edit_history_tweet_ids

        edit_controls: dict[str, Any] | Unset = UNSET
        if not isinstance(self.edit_controls, Unset):
            edit_controls = self.edit_controls.to_dict()

        poll: dict[str, Any] | Unset = UNSET
        if not isinstance(self.poll, Unset):
            poll = self.poll.to_dict()

        card: dict[str, Any] | Unset = UNSET
        if not isinstance(self.card, Unset):
            card = self.card.to_dict()

        article: dict[str, Any] | Unset = UNSET
        if not isinstance(self.article, Unset):
            article = self.article.to_dict()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "id": id,
                "text": text,
                "created_at": created_at,
                "collected_at": collected_at,
                "author_id": author_id,
            }
        )
        if url is not UNSET:
            field_dict["url"] = url
        if lang is not UNSET:
            field_dict["lang"] = lang
        if author is not UNSET:
            field_dict["author"] = author
        if conversation_id is not UNSET:
            field_dict["conversation_id"] = conversation_id
        if in_reply_to_id is not UNSET:
            field_dict["in_reply_to_id"] = in_reply_to_id
        if in_reply_to_user_id is not UNSET:
            field_dict["in_reply_to_user_id"] = in_reply_to_user_id
        if in_reply_to_handle is not UNSET:
            field_dict["in_reply_to_handle"] = in_reply_to_handle
        if quoted_id is not UNSET:
            field_dict["quoted_id"] = quoted_id
        if quoted_tweet is not UNSET:
            field_dict["quoted_tweet"] = quoted_tweet
        if retweeted_id is not UNSET:
            field_dict["retweeted_id"] = retweeted_id
        if retweeted_tweet is not UNSET:
            field_dict["retweeted_tweet"] = retweeted_tweet
        if replies is not UNSET:
            field_dict["replies"] = replies
        if retweets is not UNSET:
            field_dict["retweets"] = retweets
        if likes is not UNSET:
            field_dict["likes"] = likes
        if quotes is not UNSET:
            field_dict["quotes"] = quotes
        if bookmarks is not UNSET:
            field_dict["bookmarks"] = bookmarks
        if views is not UNSET:
            field_dict["views"] = views
        if media is not UNSET:
            field_dict["media"] = media
        if urls is not UNSET:
            field_dict["urls"] = urls
        if hashtags is not UNSET:
            field_dict["hashtags"] = hashtags
        if cashtags is not UNSET:
            field_dict["cashtags"] = cashtags
        if mentions is not UNSET:
            field_dict["mentions"] = mentions
        if mentioned_users is not UNSET:
            field_dict["mentioned_users"] = mentioned_users
        if is_retweet is not UNSET:
            field_dict["is_retweet"] = is_retweet
        if is_quote is not UNSET:
            field_dict["is_quote"] = is_quote
        if is_reply is not UNSET:
            field_dict["is_reply"] = is_reply
        if source is not UNSET:
            field_dict["source"] = source
        if is_pinned is not UNSET:
            field_dict["is_pinned"] = is_pinned
        if possibly_sensitive is not UNSET:
            field_dict["possibly_sensitive"] = possibly_sensitive
        if display_text_range is not UNSET:
            field_dict["display_text_range"] = display_text_range
        if edit_history_tweet_ids is not UNSET:
            field_dict["edit_history_tweet_ids"] = edit_history_tweet_ids
        if edit_controls is not UNSET:
            field_dict["edit_controls"] = edit_controls
        if poll is not UNSET:
            field_dict["poll"] = poll
        if card is not UNSET:
            field_dict["card"] = card
        if article is not UNSET:
            field_dict["article"] = article

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.article import Article  # noqa: PLC0415
        from ..models.card import Card  # noqa: PLC0415
        from ..models.media import Media  # noqa: PLC0415
        from ..models.mentioned_user import MentionedUser  # noqa: PLC0415
        from ..models.poll import Poll  # noqa: PLC0415
        from ..models.tweet_edit_controls import TweetEditControls  # noqa: PLC0415
        from ..models.user import User  # noqa: PLC0415

        d = dict(src_dict)
        id = d.pop("id")

        text = d.pop("text")

        created_at = datetime.datetime.fromisoformat(d.pop("created_at"))

        collected_at = datetime.datetime.fromisoformat(d.pop("collected_at"))

        author_id = d.pop("author_id")

        url = d.pop("url", UNSET)

        lang = d.pop("lang", UNSET)

        _author = d.pop("author", UNSET)
        author: User | Unset
        if isinstance(_author, Unset):
            author = UNSET
        else:
            author = User.from_dict(_author)

        conversation_id = d.pop("conversation_id", UNSET)

        in_reply_to_id = d.pop("in_reply_to_id", UNSET)

        in_reply_to_user_id = d.pop("in_reply_to_user_id", UNSET)

        in_reply_to_handle = d.pop("in_reply_to_handle", UNSET)

        quoted_id = d.pop("quoted_id", UNSET)

        _quoted_tweet = d.pop("quoted_tweet", UNSET)
        quoted_tweet: Tweet | Unset
        if isinstance(_quoted_tweet, Unset):
            quoted_tweet = UNSET
        else:
            quoted_tweet = Tweet.from_dict(_quoted_tweet)

        retweeted_id = d.pop("retweeted_id", UNSET)

        _retweeted_tweet = d.pop("retweeted_tweet", UNSET)
        retweeted_tweet: Tweet | Unset
        if isinstance(_retweeted_tweet, Unset):
            retweeted_tweet = UNSET
        else:
            retweeted_tweet = Tweet.from_dict(_retweeted_tweet)

        replies = d.pop("replies", UNSET)

        retweets = d.pop("retweets", UNSET)

        likes = d.pop("likes", UNSET)

        quotes = d.pop("quotes", UNSET)

        bookmarks = d.pop("bookmarks", UNSET)

        views = d.pop("views", UNSET)

        _media = d.pop("media", UNSET)
        media: list[Media] | Unset = UNSET
        if _media is not UNSET:
            media = []
            for media_item_data in _media:
                media_item = Media.from_dict(media_item_data)

                media.append(media_item)

        urls = cast(list[str], d.pop("urls", UNSET))

        hashtags = cast(list[str], d.pop("hashtags", UNSET))

        cashtags = cast(list[str], d.pop("cashtags", UNSET))

        mentions = cast(list[str], d.pop("mentions", UNSET))

        _mentioned_users = d.pop("mentioned_users", UNSET)
        mentioned_users: list[MentionedUser] | Unset = UNSET
        if _mentioned_users is not UNSET:
            mentioned_users = []
            for mentioned_users_item_data in _mentioned_users:
                mentioned_users_item = MentionedUser.from_dict(mentioned_users_item_data)

                mentioned_users.append(mentioned_users_item)

        is_retweet = d.pop("is_retweet", UNSET)

        is_quote = d.pop("is_quote", UNSET)

        is_reply = d.pop("is_reply", UNSET)

        source = d.pop("source", UNSET)

        is_pinned = d.pop("is_pinned", UNSET)

        possibly_sensitive = d.pop("possibly_sensitive", UNSET)

        display_text_range = cast(list[int], d.pop("display_text_range", UNSET))

        edit_history_tweet_ids = cast(list[str], d.pop("edit_history_tweet_ids", UNSET))

        _edit_controls = d.pop("edit_controls", UNSET)
        edit_controls: TweetEditControls | Unset
        if isinstance(_edit_controls, Unset):
            edit_controls = UNSET
        else:
            edit_controls = TweetEditControls.from_dict(_edit_controls)

        _poll = d.pop("poll", UNSET)
        poll: Poll | Unset
        if isinstance(_poll, Unset):
            poll = UNSET
        else:
            poll = Poll.from_dict(_poll)

        _card = d.pop("card", UNSET)
        card: Card | Unset
        if isinstance(_card, Unset):
            card = UNSET
        else:
            card = Card.from_dict(_card)

        _article = d.pop("article", UNSET)
        article: Article | Unset
        if isinstance(_article, Unset):
            article = UNSET
        else:
            article = Article.from_dict(_article)

        tweet = cls(
            id=id,
            text=text,
            created_at=created_at,
            collected_at=collected_at,
            author_id=author_id,
            url=url,
            lang=lang,
            author=author,
            conversation_id=conversation_id,
            in_reply_to_id=in_reply_to_id,
            in_reply_to_user_id=in_reply_to_user_id,
            in_reply_to_handle=in_reply_to_handle,
            quoted_id=quoted_id,
            quoted_tweet=quoted_tweet,
            retweeted_id=retweeted_id,
            retweeted_tweet=retweeted_tweet,
            replies=replies,
            retweets=retweets,
            likes=likes,
            quotes=quotes,
            bookmarks=bookmarks,
            views=views,
            media=media,
            urls=urls,
            hashtags=hashtags,
            cashtags=cashtags,
            mentions=mentions,
            mentioned_users=mentioned_users,
            is_retweet=is_retweet,
            is_quote=is_quote,
            is_reply=is_reply,
            source=source,
            is_pinned=is_pinned,
            possibly_sensitive=possibly_sensitive,
            display_text_range=display_text_range,
            edit_history_tweet_ids=edit_history_tweet_ids,
            edit_controls=edit_controls,
            poll=poll,
            card=card,
            article=article,
        )

        tweet.additional_properties = d
        return tweet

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
