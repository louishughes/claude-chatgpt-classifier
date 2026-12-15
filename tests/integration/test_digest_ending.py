"""NOTE-019: the digest's status is checked against how the chat ends.

Three endings from the first real score: an assistant offer after a
delivered result (settled), a user question nobody answered (open), and an
explicit "thanks, done" (settled). The fake model always gets it wrong, so
each test shows the rule correcting it, with a flag for the reviewer.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import pytest
from sqlalchemy import select
from sqlalchemy.orm import Session

from knowledge_engine.digest.contract import ChatStatus
from knowledge_engine.digest.ending import (
    STATUS_FOR,
    Ending,
    _awaits_user,
    _ends_on_offer,
    chat_ending,
)
from knowledge_engine.digest.stage import DigestStage, chat_messages
from knowledge_engine.importer.records import ConversationRow
from knowledge_engine.importer.run import run_import
from knowledge_engine.infrastructure.db import create_sqlite_engine, database_path
from knowledge_engine.providers.base import FakeProvider, ModelRequest
from knowledge_engine.providers.ledger import ModelStageRunner
from knowledge_engine.rendering.transcript import load_conversation
from knowledge_engine.settings import EgressPolicy, Settings

_TAG = re.compile(r"^\[m:([^\]]+)\] (\w+):\n(.+)$", re.M)

OFFER = [
    ("user", "Draw a lighthouse at dusk for the cover of my synthetic zine."),
    (
        "assistant",
        "Here is the lighthouse at dusk, with warm light on the water. "
        "Want me to make a version in portrait format?",
    ),
]
QUESTION = [
    ("user", "Which paint works on a synthetic garden fence?"),
    ("assistant", "Exterior acrylic suits most fences. Clean and dry the wood first."),
    ("user", "And how many coats should I plan for on rough timber?"),
]
THANKS = [
    ("user", "How do I reset the synthetic router to factory settings?"),
    ("assistant", "Hold the reset button for ten seconds until the lights blink."),
    ("user", "Thanks, that's done!"),
    ("assistant", "You're welcome. Let me know if anything else comes up."),
]
PLAIN = [
    ("user", "Explain what a synthetic compost heap needs."),
    ("assistant", "Greens, browns, air and water, turned now and then."),
]


def _chat(cid: str, turns: list[tuple[str, str]]) -> dict[str, Any]:
    mapping: dict[str, Any] = {"root": {"id": "root", "parent": None, "children": []}}
    parent = "root"
    for i, (role, text) in enumerate(turns):
        node = f"{cid}-{i}"
        mapping[node] = {
            "id": node,
            "parent": parent,
            "children": [],
            "message": {
                "id": node,
                "author": {"role": role},
                "create_time": 1704067200.0 + 60 * i,
                "content": {"content_type": "text", "parts": [text]},
                "metadata": {},
            },
        }
        mapping[parent]["children"].append(node)
        parent = node
    return {
        "id": cid,
        "title": f"Synthetic {cid}",
        "create_time": 1704067200.0,
        "mapping": mapping,
        "current_node": parent,
    }


@pytest.fixture
def session(tmp_path: Path) -> Any:
    export = tmp_path / "export"
    export.mkdir()
    chats = [
        _chat("offer", OFFER),
        _chat("question", QUESTION),
        _chat("thanks", THANKS),
        _chat("plain", PLAIN),
    ]
    (export / "conversations.json").write_text(json.dumps(chats), encoding="utf-8")
    settings = Settings(workspace_root=tmp_path / "ws")
    run_import(export, "acct", format_id=None, settings=settings)
    engine = create_sqlite_engine(database_path(settings))
    with Session(engine) as s:
        yield s
    engine.dispose()


def _wrong(request: ModelRequest) -> dict[str, Any]:
    """A digest whose status is the opposite of the right one."""
    message_id, _, text = _TAG.findall(request.input_text)[-1]
    cite = [{"message_id": f"[m:{message_id}]", "text": " ".join(text.split()[:4])}]
    wrong = "settled" if "coats" in request.input_text else "open"
    return {
        "summary": [{"text": "Something was discussed.", "quotes": cite}],
        "status": {"value": wrong, "quotes": cite},
        "intent": {"value": "learn", "text": "Find out.", "quotes": cite},
    }


def _digest(session: Session, native: str) -> Any:
    cid = session.scalar(
        select(ConversationRow.conversation_id).where(
            ConversationRow.native_conversation_id == native
        )
    )
    chat = load_conversation(session, cid)
    stage = DigestStage(
        ModelStageRunner(session, FakeProvider(_wrong), EgressPolicy(text_llm=True))
    )
    outcome = stage.run(chat)
    assert outcome.digest is not None
    return chat, outcome.digest


@pytest.mark.parametrize(
    ("native", "ending", "status"),
    [
        ("question", Ending.USER_QUESTION, ChatStatus.OPEN),
        ("thanks", Ending.USER_DONE, ChatStatus.SETTLED),
    ],
)
def test_the_ending_decides_the_status_and_flags_the_change(
    session: Session, native: str, ending: Ending, status: ChatStatus
) -> None:
    chat, digest = _digest(session, native)
    found = chat_ending(chat_messages(chat), chat)
    assert found.ending is ending
    assert digest.status is status
    # The new status cites the message that decided it.
    assert digest.status_item is not None
    assert digest.status_item.message_ids == (found.message.native_id,)  # type: ignore[union-attr]
    [flag] = [f for f in digest.flags if f.field == "status"]
    assert f"to {status.value}" in flag.reason and ending.value in flag.reason


def test_an_unanswered_offer_leaves_the_chat_open(session: Session) -> None:
    # Restart ticket 7 (owner decision RS-10 and approved test change, 15 Dec
    # 2026): this case used to expect "settled" (NOTE-019). An offer the user
    # never took up now leaves the chat open.
    chat, digest = _digest(session, "offer")
    assert chat_ending(chat_messages(chat), chat).ending is Ending.ASSISTANT_OFFER
    assert digest.status is ChatStatus.OPEN


def test_no_rule_leaves_the_models_reading_alone(session: Session) -> None:
    chat, digest = _digest(session, "plain")
    assert chat_ending(chat_messages(chat), chat).ending is Ending.OTHER
    assert digest.status is ChatStatus.OPEN  # what the model said
    assert not [f for f in digest.flags if f.field == "status"]


def test_an_offer_with_nothing_delivered_is_not_settled(session: Session) -> None:
    # A bare "Want me to start?" may be a clarifying question: no rule applies.
    chat, _ = _digest(session, "offer")
    messages = chat_messages(chat)
    bare = messages[-1].__class__(
        messages[-1].native_id, messages[-1].revision_id, messages[-1].role, "Want me to start?"
    )
    assert chat_ending([messages[0], bare], chat).ending is Ending.OTHER


# --- Restart ticket 7: an ending that waits on the user (owner decision RS-10) ---


@pytest.mark.parametrize(
    "text",
    [
        "Here are three synthetic names: Alder, Birch and Cedar. Which one do you like?",
        "Here are the options above. Pick one and I'll draft the label.",
        "I changed the synthetic setting. Does that fix it?",
        "Try this synthetic patch and let me know if it works.",
        "Here is the synthetic logo in two styles. Do you prefer the round one or the square?",
    ],
)
def test_a_closing_ask_to_choose_or_confirm_waits_on_the_user(text: str) -> None:
    assert _awaits_user(text)
    assert STATUS_FOR[Ending.AWAITS_USER] is ChatStatus.OPEN


@pytest.mark.parametrize(
    "text",
    [
        # A plain offer of more help still reads as settled (assistant_offer).
        "Here is the synthetic shed in blue. Want me to make a green version too?",
        # "Which" early in a long answer is part of the answer, not the ending.
        "Which synthetic paint suits a shed depends on the wood. Oil paint lasts longest. "
        "It needs two coats. Let me know if you need anything else.",
    ],
)
def test_a_plain_offer_or_an_early_which_does_not_wait_on_the_user(text: str) -> None:
    assert not _awaits_user(text)


def test_a_closing_list_of_options_waits_on_the_user() -> None:
    names = "Here are some synthetic names:\n\n1. Alder\n2. Birch\n3. Cedar"
    assert _awaits_user(names)
    two = "Two synthetic choices:\n- Alder\n- Birch"
    assert not _awaits_user(two)  # two lines can be a contrast, not a menu
    assert _awaits_user("Here is the synthetic draft. Does this colour feel right?")
    assert _awaits_user("Here is the synthetic list. Let me know what size you want.")


def test_a_closing_next_step_is_an_offer() -> None:
    # restart-7-v3 (owner decision RS-10): a suggested next step the user
    # never took up is an offer, so the chat reads as open.
    assert _ends_on_offer("Here is the synthetic plan. The next step is to sand the shed.")
    assert not _ends_on_offer("The next step is to sand it. Then paint it twice.")
