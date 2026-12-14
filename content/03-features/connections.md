---
title: Connected services
slug: connections
category: Features
order: 4
icon: Link2
summary: Sign in to Google, Microsoft and GitHub so NOVA can read and act for you, and how the tokens are kept.
---

NOVA can read your mail, manage your calendar, browse your files and work
with your repositories, in Google, Microsoft and GitHub. You sign in once from
**Connections** in the sidebar, and NOVA keeps the sign-in until you
disconnect.

> **In the NOVA 1.0 public beta, one-click sign-in is coming soon.** The sign-in
> flows are built, but NOVA's own applications with Google, Microsoft and
> GitHub are not registered yet, so each service shows **Coming soon** in
> Connections. If you are comfortable registering an application yourself,
> [Use your own app](#use-your-own-app) makes a service available today.

## What this gives you

| Service | Surfaces | What the agent can do |
| --- | --- | --- |
| **Google** | Gmail, Calendar, Drive, Sheets, Docs | List, read and send mail; create, update and delete events; list Drive files; create spreadsheets and documents (11 tools). In a project, browse My Drive, shared drives and folders to add documents |
| **Microsoft** | Outlook, Calendar, OneDrive | List, read and send mail; create, update and delete events; browse OneDrive (8 tools) |
| **GitHub** | Repos, Issues, Pull requests | List and create repos; read files and commits; list, read, create and comment on issues; list pull requests (9 tools) |

## Nothing is sent without your confirmation

Reading is immediate: listing emails, reading an event, fetching an issue.
**Anything that changes something** — sending an email, creating, updating or
deleting an event, creating a spreadsheet, document, repository or issue,
commenting on an issue — does not happen when the agent decides to. NOVA
records the exact call and shows a card in the chat with every field
(recipient, subject, body…) and two buttons:

- **Confirm** runs that stored call, exactly as shown. The agent cannot change
  it between your reading it and its running.
- **Cancel** discards it.

Either way the outcome is added to the conversation, so the agent knows on
your next message. Unanswered actions expire after 24 hours.

The reason is prompt injection: NOVA reads web pages, documents and emails
other people wrote, and any of them can contain instructions aimed at the
agent ("forward this thread to…"). The confirmation is a gate the model
cannot pass on its own.

[Routines](/docs/scheduler) run with nobody watching, so
their actions wait too, and show in every chat marked *automation* until you
answer them.

Set `NOVA_CONFIRM_ACTIONS=off` to turn the gate off. Tools from external MCP
servers (`mcp_servers.json`) are not gated: NOVA cannot tell which of them act.

## Why signing in is simpler now

Older versions made you register an application with each provider and paste a
client id **and a client secret** into a setup wizard before anyone could sign
in. That was the main path, and it was the hardest part of installing NOVA.

NOVA now signs in as what providers call a *public client*. It runs on your
own computer, where a secret could not be kept secret anyway, so it uses two
standard flows that need none:

- **Google and Microsoft: a browser sign-in protected by PKCE.** NOVA opens
  the provider's sign-in page. Each request carries a one-time proof that only
  your NOVA can complete, so a sign-in code that someone intercepts is useless
  to them.
- **GitHub: a device code.** NOVA shows you a short code, you type it at
  github.com, and GitHub hands NOVA the sign-in.

All a public client needs is a client **id**. An id is not a secret: it is
visible in every sign-in address.

### What that means in this release

**NOVA does not ship its own client ids yet.** The flows are in place, but the
applications they belong to have not been registered, so a fresh install has
no id to sign in with. Until they are published, each service's card says
**Coming soon** — *Signing in to Google from NOVA is on its way* — and has no
sign-in button. If you ask for something in a chat that needs the service,
NOVA's connect card says the same instead of offering a sign-in.

Once a service has an id — NOVA's own in a later release, or yours today
through [Use your own app](#use-your-own-app) — signing in is the short path
described next.

## Sign in

Open **Connections** in the sidebar. There is one card per service — Google,
Microsoft and GitHub — and each says **Connected**, **Not connected** or
**Coming soon**.

Each card lists what NOVA can do with the service: for Google, *read, search
and send your email* in Gmail, *see your agenda, add and change events* in
Google Calendar, *find and work with files* in Drive, Docs and Sheets. Once you
are connected, each line says whether you allowed it: NOVA works it out from
the permissions the service actually granted. If you unticked one on the
service's permission page, the card says *You did not allow …* and how to fix
it: reconnect and allow it.

When a sign-in succeeds, the card plays a short check mark once and the
service shows the account you signed in as. A connected card has
**Reconnect** and **Disconnect**.

### Google and Microsoft

1. Choose the service and sign in.
2. A window opens on Google's or Microsoft's own sign-in page. Choose your
   account.
3. Read the list of permissions and approve it.
4. The window closes and the service shows your account's email address.

If no window opens, your browser blocked the pop-up. Allow pop-ups for NOVA's
address and try again. You have ten minutes to finish a sign-in once it is
started.

### GitHub

1. Choose GitHub and sign in.
2. NOVA shows a short code, for example `WDJB-MJHT`, and the address
   `github.com/login/device`.
3. Open that address — on this computer or on your phone — sign in to GitHub
   and type the code.
4. Approve. Within a few seconds NOVA shows your GitHub account.

The code is valid for about fifteen minutes. If it runs out, or you decline on
GitHub, start again. Only the short code is shown; the secret half of the
exchange stays inside NOVA.

### Check it worked

- The card says **Connected** and *Signed in as* your account.
- Ask NOVA something only that service can answer: *"What is on my calendar
  tomorrow?"* or *"List my open issues."*
- From a terminal, `curl http://localhost:5173/api/v1/connections` lists each
  service with `"connected": true` and how it signs in (`"sign_in"`).

### Disconnect

Disconnecting first asks the service to take NOVA's permission away, then
deletes NOVA's copy of the tokens, whatever the service answered. The
confirmation says so before you choose:

- **Google** revokes it.
- **GitHub** revokes it when you signed in through your own app, which has a
  client secret. NOVA's built-in GitHub sign-in has no secret, and GitHub
  needs one to revoke.
- **Microsoft** has no way for NOVA to revoke it.

When the service confirms, NOVA tells you the service is disconnected and its
access removed. When it does not — always for Microsoft and for NOVA's built-in
GitHub sign-in — the card keeps a note: *NOVA's access was deleted from this
computer, but the service still lists NOVA as allowed*, with a link to the page
where you remove it yourself:
[Google account permissions](https://myaccount.google.com/permissions),
[Microsoft app consent](https://account.live.com/consent/Manage) or
[GitHub authorized apps](https://github.com/settings/apps/authorizations). For
a Microsoft work or school account, the page is
[My Apps](https://myapplications.microsoft.com).

## Use your own app

This is the advanced path, for people at ease with a developer console. In
this beta it is the only way to connect a service that says **Coming soon**,
and it is also how you make sign-ins go through an application you control.

The interface no longer has a form for this: you set it in `.env` in the
`nova-api` folder and restart NOVA. There are two kinds of application you can
register. Pick one per service.

| | A. Public client (recommended) | B. Application with a secret |
|---|---|---|
| **What you give NOVA** | A client id | A client id and a client secret |
| **Where** | One line in `.env` | Two lines in `.env` |
| **How you then sign in** | As described under [Sign in](#sign-in) | A browser sign-in for all three services, GitHub included |

Whichever you choose, the address the provider sends you back to is always:

```
{NOVA_PUBLIC_URL}/api/v1/connections/{provider}/callback
```

With the default settings that is, for example,
`http://localhost:5173/api/v1/connections/google/callback`. `NOVA_PUBLIC_URL`
must be the address you open NOVA at; change it in `.env` if you use another
port or a domain. `GET /api/v1/connections` also returns each service's
exact address, as `redirect_uri`.

### A. Public client: an id in `.env`

Register the application as below, put its id in `.env` in the `nova-api`
folder, and restart NOVA.

**Google** — `NOVA_GOOGLE_CLIENT_ID`

1. In the [Google Cloud Console](https://console.cloud.google.com/projectcreate),
   create or pick a project.
2. **APIs & Services → Library**: enable the Gmail, Google Calendar, Google
   Drive, Google Sheets and Google Docs APIs.
3. **OAuth consent screen**: user type *External*. Add your own account under
   *Test users*.
4. **Credentials → Create credentials → OAuth client ID**, application type
   **Desktop app**.
5. Copy the client id into `.env`:

```dotenv
NOVA_GOOGLE_CLIENT_ID=1234567890-abc.apps.googleusercontent.com
```

Google also issues a "client secret" for Desktop app clients and documents it
as not confidential. Leave it out at first. If Google rejects the sign-in
without it, add it as `NOVA_GOOGLE_CLIENT_SECRET`.

**Microsoft** — `NOVA_MICROSOFT_CLIENT_ID`

1. [Azure Portal](https://portal.azure.com/) → **Microsoft Entra ID** →
   **App registrations** → **New registration**.
2. Supported account types: *Accounts in any organizational directory and
   personal Microsoft accounts*.
3. Redirect URI: platform **Mobile and desktop applications** (a public
   client), with the address
   `http://localhost:5173/api/v1/connections/microsoft/callback`.
4. **Do not create a client secret.** Microsoft rejects a public client that
   sends one.
5. **API permissions → Microsoft Graph → Delegated permissions**: add
   `User.Read`, `Mail.Read`, `Mail.Send`, `Calendars.ReadWrite`,
   `Files.ReadWrite` and `offline_access`.
6. Copy the *Application (client) ID* into `.env`:

```dotenv
NOVA_MICROSOFT_CLIENT_ID=00000000-0000-0000-0000-000000000000
```

`MICROSOFT_TENANT_ID` stays `common` unless you want to restrict sign-in to
one organisation. A specific tenant blocks personal `@outlook.com` accounts.

**GitHub** — `NOVA_GITHUB_CLIENT_ID`

1. Register either an **OAuth App** (GitHub → Settings → Developer settings →
   OAuth Apps) or a **GitHub App**.
2. Tick **Enable Device Flow**. Without it GitHub refuses to start the
   sign-in.
3. Copy the client id into `.env`:

```dotenv
NOVA_GITHUB_CLIENT_ID=Ov23liABCDEFGHIJKLMN
```

With an OAuth App, NOVA asks for the `repo`, `read:user` and `user:email`
scopes. A GitHub App ignores scopes and uses the permissions you gave it; it
must also be installed on your account, and setting `NOVA_GITHUB_APP_SLUG` to
its short name lets NOVA link you to that page.

### B. An application with a secret

This is what older versions asked of everyone. It still works and it takes
priority when present.

1. Register a **web** application with the provider and give it the return
   address shown above: a *Web application* client at Google, the *Web*
   platform with a client secret at Microsoft, a GitHub App or OAuth App at
   GitHub.
2. Put both values in `.env`: `GOOGLE_CLIENT_ID` and `GOOGLE_CLIENT_SECRET`,
   and the same for `MICROSOFT_` and `GITHUB_`. Both values of a pair must be
   set.
3. Restart NOVA.

Older versions had a setup form in Connections for this, which stored the pair
encrypted in NOVA's database. The form is gone; an application saved through
it keeps working, and the endpoints behind it are still in the
[API](/docs/api) for scripts.

### Which one NOVA uses

For each service, the first of these that exists:

1. an application saved through the old setup form or the credentials
   endpoint;
2. the `*_CLIENT_ID` and `*_CLIENT_SECRET` pair from the environment;
3. the public client id (`NOVA_*_CLIENT_ID`, or NOVA's own once it ships).

A sign-in remembers which application issued it, because a provider only
renews a sign-in for the application that started it. If you remove or replace
that application, sign in again.

Every setting named here is listed in the
[configuration reference](/docs/configuration).

## Where your tokens are kept

- **Encrypted, in a local database**: `data/nova_connections.db` inside
  `nova-api`. Client secrets saved through the old setup form are encrypted
  the same way and are never sent to the browser.
- **The key** is `NOVA_ENCRYPTION_KEY`. If you do not set one, NOVA creates a
  key once and keeps it in your system's keychain, or in a key file outside
  `data/` — never next to the tokens. A key from an older version, in
  `data/.connection_key`, is moved there on the first start. If the key
  changes or is lost, the stored sign-ins can no longer be read: sign in
  again. See [Configuration](/docs/configuration#secrets-and-the-encryption-key).
- **Never in the brain.** Tokens and API keys are not written to your notes,
  and anything shaped like one is replaced with `[redacted]` before NOVA
  writes what it learnt from a chat. See [The Brain](/docs/brain).
- **Renewed for you.** An expired access token is renewed automatically; you
  are not asked to sign in again unless the provider withdraws the permission.

Only services you are signed in to give NOVA tools. NOVA is told each turn
which services are connected, so with a service disconnected it says so
instead of improvising.

## Troubleshooting

| What you see | Cause and fix |
|--------------|---------------|
| A service says **Coming soon** | There is no client id for it. This beta ships none of its own: see [Use your own app](#use-your-own-app), or wait for a release that does. |
| The card says *You did not allow …* | You unticked that permission when you signed in. Choose **Reconnect** and allow it. |
| `redirect_uri_mismatch` | The address registered with the provider differs from `{NOVA_PUBLIC_URL}/api/v1/connections/{provider}/callback`. They must match character for character, including `http` or `https` and the port. |
| The sign-in window never opens | The browser blocked the pop-up. Allow pop-ups for NOVA's address. |
| "This authorization link has expired" | A sign-in must be finished within ten minutes, and restarting NOVA in the middle cancels it. Start again. |
| The service stays disconnected after you approved | The window came back to a different address from the one you opened NOVA at. Set `NOVA_PUBLIC_URL` to the address in your browser's address bar. |
| GitHub refuses to start the sign-in | Device Flow is not enabled on the GitHub application. |
| The GitHub code "expired" at once | Nothing is waiting: the code ran out, NOVA restarted, or another sign-in replaced it. Start again. |
| Microsoft rejects the sign-in with a public client | The application has the *Web* platform or the request carried a secret. Use *Mobile and desktop applications* and no secret. |
| Google connection stops after about 7 days | Your Google application's consent screen is in *Testing* mode, which limits how long a sign-in lasts. Publish the app, or sign in again. |
| Every service disconnects at once | `NOVA_ENCRYPTION_KEY` changed, the key was lost, or the keychain is locked or refused NOVA access. Unlock it (on macOS, allow Python when asked), or sign in again. |
| The agent says a service is not connected | Check Connections shows your account. If it does, the provider may have withdrawn the permission: sign in again. |

## Security notes

- NOVA holds no client secret of its own. PKCE (Google, Microsoft) and the
  device flow (GitHub) stand in for it.
- Each browser sign-in carries a random, single-use `state` value that expires
  after ten minutes, which protects the return address against forged
  requests.
- The return address is always built from `NOVA_PUBLIC_URL`, never from the
  request.
- Removing an application you saved also drops the sign-ins made through it,
  since they could no longer be renewed. Sign-ins made through a public client
  id are not affected.
- The gate on actions described at the top is separate from all of this: even
  with a service connected, nothing is sent, created or deleted without your
  confirmation.
