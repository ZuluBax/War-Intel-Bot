"""Torn's API terms: wherever a key is entered, show how it is used in five fields (Data Storage,
Data Sharing, Purpose of Use, Key Storage & Sharing, Key Access Level), using Torn's own wording."""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

import discord

from app.discord.api_terms import TORN_KEY_TERMS, torn_key_terms_embed
from app.discord.setup_commands import register_setup

ROOT = Path(__file__).resolve().parent.parent
LABELS = ["Data Storage", "Data Sharing", "Purpose of Use", "Key Storage & Sharing", "Key Access Level"]


def test_the_five_fields_torn_asks_for_are_present_in_order() -> None:
    assert [label for label, _ in TORN_KEY_TERMS] == LABELS


def test_the_table_tells_the_truth_about_what_the_bot_does() -> None:
    text = " ".join(value for _, value in TORN_KEY_TERMS)
    assert "encrypted" in text  # keys are Fernet-encrypted at rest
    assert "never logged" in text
    assert "Limited" in text  # the access level the bot asks for
    assert "FFScouter" in text  # the other service that receives data
    assert "operator" in text  # the operator can access stored data
    assert "Faction" in text  # war information is visible to the Discord server


def test_the_embed_has_the_five_fields_and_fits_discords_limits() -> None:
    embed = torn_key_terms_embed()
    assert [f.name for f in embed.fields] == LABELS
    for f in embed.fields:
        assert len(f.value) <= 1024, f.name  # Discord's limit for a field value
        assert not f.inline
    assert len(embed.title or "") <= 256
    assert len(embed.to_dict().get("description", "")) <= 4096
    assert sum(len(f.name) + len(f.value) for f in embed.fields) <= 6000


def _group() -> discord.app_commands.Group:
    added: list[discord.app_commands.Group] = []
    bot = SimpleNamespace(
        settings=SimpleNamespace(torn_api_base_url="https://api.torn.com/v2"),
        tree=SimpleNamespace(add_command=added.append),
        services=None,
    )
    register_setup(bot)  # type: ignore[arg-type]
    return added[0]


def test_setup_terms_command_exists_and_torn_key_points_to_it() -> None:
    group = _group()
    commands = {c.name: c for c in group.commands}
    assert "terms" in commands
    key_cmd = commands["torn-key"]
    assert "/setup terms" in key_cmd.description
    assert "/setup terms" in str(key_cmd._params["key"].description)


def test_every_setup_command_and_option_description_fits_discords_100_character_limit() -> None:
    for c in _group().commands:
        assert len(str(c.description)) <= 100, (c.name, len(str(c.description)))
        for p in c._params.values():
            assert len(str(p.description)) <= 100, (c.name, p.name)


def test_the_terms_of_service_document_carries_the_same_table() -> None:
    tos = (ROOT / "TERMS_OF_SERVICE.md").read_text(encoding="utf-8")
    for label in LABELS:
        assert label in tos, label
    assert "/setup terms" in tos
