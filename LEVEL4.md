# Level4 patches to Zulip Server

This branch (`level4-chat-13.x`), the only one in this repository, is
Zulip Server 13.5 plus the changes below: the Level4 Chat server.
Rebase it onto each new upstream release before upgrading a server.

## Mobile login back to an organization's own app

Zulip sends the result of a mobile web login (SSO and similar) to
`zulip://login?...`, which only the official Zulip app handles. The
`REALM_MOBILE_URL_SCHEMES` setting lets an organization send it to its own
app instead: it maps the organization's URL to that app's URL scheme,
which is the app's ID. Organizations not listed keep `zulip://`.

The change is one spot: `create_response_for_otp_flow` in
`zerver/views/auth.py`.

```python
# /etc/zulip/settings.py
REALM_MOBILE_URL_SCHEMES = {
    "https://chat.bmi.pusan.ac.kr": "kr.ac.pusan.bmi.chat",
}
```

With docker-zulip, set it in the environment (a value starting with `{` is
written as a Python literal):

```yaml
SETTING_REALM_MOBILE_URL_SCHEMES: '{"https://chat.bmi.pusan.ac.kr": "kr.ac.pusan.bmi.chat"}'
```

In a listed organization, SSO login in the official Zulip app no longer
comes back to that app. Password login still works there.

`MOBILE_URL_SCHEME` is the scheme of every organization not listed, by
default `zulip`. A server whose organizations all use one app (Level4 Chat:
`kr.level4.chat`) sets only that:

```yaml
SETTING_MOBILE_URL_SCHEME: "kr.level4.chat"
```

`/api/v1/server_settings` on an organization tells its scheme as
`level4_mobile_url_scheme`, so an app that serves several servers knows
which callback to wait for.

## Organization colour

Each organization has a colour, `level4_color` (`#rrggbb`), which the Level4
Chat apps paint their navigation with, so that organizations are easy to
tell apart. A new organization starts with one of `LEVEL4_COLORS`
(`zerver/models/realms.py`), one that the fewest organizations have; the
migration that adds it gives every organization one the same way.

- `POST /register` returns it as `realm_level4_color`, and a change comes
  as a `realm`/`update` event with the property `level4_color`.
- Administrators change it with `PATCH /api/v1/realm`, `level4_color=#rrggbb`.
- `/api/v1/server_settings` on an organization returns it as
  `level4_realm_color`, for an app to show before logging in.

## Building with docker-zulip

docker-zulip builds Zulip from a Git URL and ref:

```sh
docker compose build \
  --build-arg ZULIP_GIT_URL=https://github.com/level4-kr/level4-zulip.git \
  --build-arg ZULIP_GIT_REF=level4-chat-13.x \
  zulip
```

## Checking it

1. Find the `login_url` of the login method in
   `https://<org>/api/v1/server_settings` (`external_authentication_methods`).
2. Open `https://<org><login_url>?mobile_flow_otp=<64 hex digits>` in a
   browser and finish logging in.
3. The browser should then try to open `<app id>://login?...`.

A step-by-step guide for server administrators (Korean) is in `SERVER-GUIDE.md`.

## Level4 Chat: no Zulip name

What Level4 distributes does not use the Zulip name. One generated commit
made by `tools/level4-rebrand` calls the product "Level4 Chat" everywhere
users see it and replaces the logos:

- page and email templates, the web client, the help center, the API and
  integration docs;
- strings the server passes to gettext, and a few others it shows (the
  sender name of emails, page titles);
- every translation, msgid and msgstr alike, so translations keep matching;
- the logos, the favicon and the email header.

Code identifiers, URLs, settings, comments and Kandra Labs' credits are
left alone. The script needs Pillow.

After rebasing onto a new release, run `tools/level4-rebrand` again and
commit what it changes.

## Level4 Chat: the app, not the web

Level4 Chat is used from its own app, offered at https://chat.level4.kr/.

- The links to Zulip's apps (`/apps/`, the apps page in templates and the
  web client, Welcome Bot's "apps" answer) go to https://chat.level4.kr/.
- `do_create_user` sends neither the account-registered email nor the
  onboarding emails: they point people at the web app and Zulip's apps.
  Level4 sends its own welcome when it makes a chat (the provisioning agent).
