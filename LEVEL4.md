# Level4 patches to Zulip Server

This branch (`level4-13.x`) is Zulip Server 13.5 plus the changes below.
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

## Administrators may edit any message

Upstream, only a message's sender may edit its content, within the
organization's time limit. Here organization administrators (and owners)
may edit anyone's message, at any time; `allow_message_editing` still
applies to them. Everyone else keeps upstream's rules. Deleting is
unchanged: upstream already lets `can_delete_any_message_group`
(administrators by default) delete anything.

The change is `validate_user_can_edit_message` in
`zerver/actions/message_edit.py`, and `is_content_editable` in
`web/src/message_edit.ts` so the web app offers the edit.

## Building with docker-zulip

docker-zulip builds Zulip from a Git URL and ref:

```sh
docker compose build \
  --build-arg ZULIP_GIT_URL=https://github.com/level4-kr/level4-zulip.git \
  --build-arg ZULIP_GIT_REF=level4-13.x \
  zulip
```

## Checking it

1. Find the `login_url` of the login method in
   `https://<org>/api/v1/server_settings` (`external_authentication_methods`).
2. Open `https://<org><login_url>?mobile_flow_otp=<64 hex digits>` in a
   browser and finish logging in.
3. The browser should then try to open `<app id>://login?...`.

A step-by-step guide for server administrators (Korean) is in `SERVER-GUIDE.md`.
