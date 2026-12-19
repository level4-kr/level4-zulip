# Level4 Chat's Slack-compatible incoming webhook

Level4 Chat can process incoming webhook messages written to work with Slack's
[incoming webhook API][1]. This makes it easy to quickly move your
integrations when migrating your organization from Slack to Level4 Chat.

!!! warn ""

     **Note:** In the long term, the recommended approach is to use
     Level4 Chat's native integrations, which take advantage of Level4 Chat's topics.
     There may also be some quirks when Slack's formatting system is
     translated into Level4 Chat's.

{start_tabs}

1. {!create-an-incoming-webhook.md!}

1. {!generate-webhook-url-basic.md!}

1. Use the generated URL anywhere you would use a Slack webhook.

{end_tabs}

### Related documentation

- [Slack's incoming webhook documentation][1]

- [Moving from Slack to Level4 Chat](/help/moving-from-slack)

- [Forward Slack messages into Level4 Chat](/integrations/slack)

- [Forward messages Slack <-> Level4 Chat][2] (both directions)

{!webhooks-url-specification.md!}

[1]: https://api.slack.com/messaging/webhooks
[2]: https://github.com/zulip/python-zulip-api/blob/main/zulip/integrations/bridge_with_slack/README.md
