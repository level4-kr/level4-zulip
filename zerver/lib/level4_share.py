# Level4 Chat: a person's assistant (their own bot, which Secretary runs) gets the person's direct messages and the
# messages of their channels without being invited into them. The person chooses what in Secretary, which keeps it
# here through the bot (views/level4_share.py): direct messages or not, and every channel they are subscribed to, a
# chosen few or none. A message in that choice is delivered to the bot as to a recipient (a UserMessage row, so its
# event queue gets it and it may read it later), flagged level4_shared in the event only; the bot is not added to the
# conversation and nobody sees it there.
import json
from collections.abc import Iterable
from dataclasses import dataclass

from zerver.models import Message, UserProfile
from zerver.models.bots import BotConfigData

SHARE_KEY = "level4_assistant_share"
SHARED_FLAG = "level4_shared"


@dataclass
class Share:
    dms: bool = False
    # "all" (every channel the owner is subscribed to), "none", or the chosen channels' ids.
    channels: str | list[int] = "none"

    def to_json(self) -> str:
        return json.dumps({"dms": self.dms, "channels": self.channels})


def parse_share(value: str) -> Share:
    try:
        data = json.loads(value)
    except ValueError:
        return Share()
    channels = data.get("channels")
    if isinstance(channels, list):
        channels = [int(c) for c in channels if isinstance(c, int)]
    elif channels not in ("all", "none"):
        channels = "none"
    return Share(dms=data.get("dms") is True, channels=channels)


def get_share(bot: UserProfile) -> Share:
    row = BotConfigData.objects.filter(bot_profile=bot, key=SHARE_KEY).first()
    return parse_share(row.value) if row else Share()


def set_share(bot: UserProfile, share: Share) -> None:
    if not share.dms and share.channels in ("none", []):
        BotConfigData.objects.filter(bot_profile=bot, key=SHARE_KEY).delete()
        return
    BotConfigData.objects.update_or_create(
        bot_profile=bot, key=SHARE_KEY, defaults={"value": share.to_json()}
    )


def shared_bot_ids(message: Message, recipient_ids: Iterable[int]) -> set[int]:
    """The assistants a message goes to besides its recipients: those whose owner is a recipient and chose it."""
    recipients = set(recipient_ids)
    if not recipients:
        return set()
    rows = BotConfigData.objects.filter(
        key=SHARE_KEY,
        bot_profile__realm_id=message.realm_id,
        bot_profile__is_active=True,
        bot_profile__bot_type=UserProfile.DEFAULT_BOT,
        bot_profile__bot_owner_id__in=recipients,
    ).values_list("bot_profile_id", "value")
    channel_id = message.recipient.type_id if message.is_channel_message else None
    out: set[int] = set()
    for bot_id, value in rows:
        if bot_id == message.sender_id:
            continue
        share = parse_share(value)
        if channel_id is None:
            # A direct message the assistant is in already is its own conversation, not a shared one.
            if share.dms and bot_id not in recipients:
                out.add(bot_id)
        elif share.channels == "all" or (isinstance(share.channels, list) and channel_id in share.channels):
            out.add(bot_id)
    return out
