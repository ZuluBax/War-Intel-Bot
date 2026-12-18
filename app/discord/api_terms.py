"""How the bot uses a Torn API key, in the five fields Torn's API terms require.

Torn asks every tool that takes an API key to show this wherever the key is entered, using its own
wording options (Data Storage, Data Sharing, Purpose of Use, Key Storage & Sharing, Key Access
Level). In Discord the key is entered with ``/setup torn-key``, so that command points here
(``/setup terms``) and repeats the table when the key is saved. Keep this in step with
PRIVACY_POLICY.md and TERMS_OF_SERVICE.md.
"""

from __future__ import annotations

import discord

from app.discord.embeds import base_embed

TORN_KEY_TERMS: tuple[tuple[str, str], ...] = (
    (
        "Data Storage",
        "Persistent - until this server is removed. `/setup disable` stops all processing, and the "
        "bot's operator can delete your stored data on request.",
    ),
    (
        "Data Sharing",
        "Faction. War information is posted in this Discord server's channels, so everyone who can "
        "see them can read it. The bot's operator can also access the stored data. Nobody else.",
    ),
    (
        "Purpose of Use",
        "Competitive advantage. Ranked-war intelligence for your faction: the enemy roster, their "
        "status and strength estimates.",
    ),
    (
        "Key Storage & Sharing",
        "Stored remotely securely (encrypted) / Used only for automation. The key is sent only to "
        "Torn and is never logged. An optional FFScouter key is separate: it goes only to "
        "FFScouter, along with the Torn IDs of opposing players.",
    ),
    (
        "Key Access Level",
        "Limited. A Limited Access key (or a narrowly scoped Custom key) is enough.",
    ),
)


def add_terms_fields(embed: discord.Embed) -> discord.Embed:
    """Add the five fields to an existing embed."""
    for label, value in TORN_KEY_TERMS:
        embed.add_field(name=label, value=value, inline=False)
    return embed


def torn_key_terms_embed() -> discord.Embed:
    embed = base_embed(
        "How this bot uses your Torn API key",
        description=(
            "Please read this before you run `/setup torn-key`. "
            "These are the fields Torn's API terms ask for."
        ),
    )
    return add_terms_fields(embed)
