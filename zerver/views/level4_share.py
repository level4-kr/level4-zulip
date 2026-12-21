# Level4 Chat: what a person shares with their assistant (zerver/lib/level4_share.py), kept and read by the assistant
# itself (Secretary, with the bot's key): only the owner's own default bot, and only within the owner's realm.
from typing import Literal

from django.http import HttpRequest, HttpResponse
from django.utils.translation import gettext as _
from pydantic import Json

from zerver.decorator import require_bot_user
from zerver.lib.exceptions import JsonableError
from zerver.lib.level4_share import Share, get_share, set_share
from zerver.lib.response import json_success
from zerver.lib.typed_endpoint import typed_endpoint, typed_endpoint_without_parameters
from zerver.models import Recipient, Stream, Subscription, UserProfile


def owner_of(bot: UserProfile) -> UserProfile:
    owner = bot.bot_owner
    if bot.bot_type != UserProfile.DEFAULT_BOT or owner is None or not owner.is_active or owner.is_bot:
        raise JsonableError(_("This bot has no owner to share with it."))
    return owner


def owner_channels(owner: UserProfile) -> list[dict[str, object]]:
    ids = Subscription.objects.filter(
        user_profile=owner, active=True, recipient__type=Recipient.STREAM
    ).values_list("recipient__type_id", flat=True)
    streams = Stream.objects.filter(id__in=list(ids), realm_id=owner.realm_id, deactivated=False).order_by("name")
    return [{"stream_id": s.id, "name": s.name} for s in streams]


@require_bot_user
@typed_endpoint_without_parameters
def get_assistant_share(request: HttpRequest, user_profile: UserProfile) -> HttpResponse:
    owner = owner_of(user_profile)
    share = get_share(user_profile)
    return json_success(
        request,
        data={"dms": share.dms, "channels": share.channels, "subscriptions": owner_channels(owner)},
    )


@require_bot_user
@typed_endpoint
def update_assistant_share(
    request: HttpRequest,
    user_profile: UserProfile,
    *,
    dms: Json[bool],
    channels: Json[Literal["all", "none"] | list[int]],
) -> HttpResponse:
    owner_of(user_profile)
    if isinstance(channels, list):
        channels = sorted(
            set(
                Stream.objects.filter(id__in=channels, realm_id=user_profile.realm_id).values_list(
                    "id", flat=True
                )
            )
        )
    set_share(user_profile, Share(dms=dms, channels=channels))
    return json_success(request)
