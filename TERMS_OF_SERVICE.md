# Terms of Service — Torn War Intelligence Bot

_Last updated: 2026-09-10_

By adding the Torn War Intelligence Bot ("the bot") to a Discord server, or by
using its commands, you agree to these terms. The bot is provided by the person
or group that hosts it ("the operator").

## 1. What the bot does

The bot detects Torn City ranked wars for a configured faction, retrieves the
opposing faction's **publicly available** roster from the Torn API, optionally
adds battle-strength **estimates** from FFScouter, and displays the result in
Discord. All battle-strength figures are estimates and are labelled as such.
They are not confirmed stats and may be wrong.

## 2. Acceptable use

You agree that:

- You will only configure the bot with a Torn API key you are authorised to use
  (i.e. your own, or one your faction has authorised for this purpose).
- You will use a **Limited Access** (or narrowly-scoped Custom) Torn API key.
  Providing a Full Access key is discouraged and is at your own risk.
- You will not use the bot to harass, dox, or target individuals outside the
  context of a legitimate Torn ranked war.
- You will comply with Torn City's own rules and API terms, and with
  FFScouter's terms, when using the bot.
- You will not attempt to break, overload, reverse-engineer for abuse, or gain
  unauthorised access to the bot or its host.

## 3. Torn and FFScouter

The bot is an independent tool. It is **not** affiliated with, endorsed by, or
sponsored by Torn City / Chedburn Ltd or by FFScouter. "Torn" and "FFScouter"
are the property of their respective owners. Your use of those services through
the bot is also governed by their own terms.

## 3a. How the bot uses your Torn API key

Torn's API terms ask every tool that takes an API key to say how it is used. The bot shows the same
table when you run `/setup terms` (read it before `/setup torn-key`), and again when your key is saved.

| | |
|---|---|
| Data Storage | Persistent - until this server is removed. `/setup disable` stops all processing, and the bot's operator can delete your stored data on request. |
| Data Sharing | Faction. War information is posted in this Discord server's channels, so everyone who can see them can read it. The bot's operator can also access the stored data. Nobody else. |
| Purpose of Use | Competitive advantage. Ranked-war intelligence for your faction: the enemy roster, their status and strength estimates. |
| Key Storage & Sharing | Stored remotely securely (encrypted) / Used only for automation. The key is sent only to Torn and is never logged. An optional FFScouter key is separate: it goes only to FFScouter, along with the Torn IDs of opposing players. |
| Key Access Level | Limited. A Limited Access key (or a narrowly scoped Custom key) is enough. |

If Torn rejects, disables or pauses a key, the bot removes it and stops asking Torn for data for that
server, and says so in the server's war room. A server admin can add a working key with `/setup torn-key`.

## 4. No automation of gameplay

The bot never performs any in-game action in Torn. It only reads data via the
official API. Deciding whether and how to attack is entirely up to you.

## 5. Availability and changes

- The bot is provided **"as is"** and **"as available"**, with no guarantee of
  uptime, accuracy, or fitness for any particular purpose.
- The operator may change, suspend, or discontinue the bot, or any feature, at
  any time.
- These terms may be updated; continued use after a change means you accept it.

## 6. Limitation of liability

To the maximum extent permitted by law, the operator is not liable for any
losses (in-game or otherwise), damages, or consequences arising from use of, or
inability to use, the bot — including from inaccurate estimates, missed wars,
API downtime, or data loss. Estimates are guidance only; act on them at your
own risk.

## 7. Termination

You may remove the bot from your server, or run `/setup disable`, at any time.
The operator may remove the bot from any server or revoke access for a breach
of these terms.

## 8. Contact

Contact the operator of the bot instance you use. For the software itself, use
the project's issue tracker.
