"""The chat's status, decided once for the whole chat (NOTE-034).

The NOTE-013 pass 1 score found status right in only 3 of 10 notes, wrong
in both directions. Before this, two checks ran one after the other: one
set the status from the ending (NOTE-019), then another could flip it back
because of an open question (NOTE-028). Each looked at less than the whole
picture, and a long chat could get two contradicting flags. Now the status
is decided **once**, after the parts are merged and their open questions
reconciled (NOTE-032), from two things only:

* the **ending**: how the chat's last turns read (``digest/ending.py``);
* the **open questions still open after reconciling**, from every part,
  before the merge cuts the list to its maximum. Only a question that
  **cites the last exchange** (the user's last message or anything after
  it) counts. A question from earlier in the chat may have been answered
  later, so on its own it says nothing about how the chat ended.

Rule table (first matching row wins):

====  ===================================  ==========================  ==============
Row   Ending                               Open question in the last   Status
                                           exchange?
====  ===================================  ==========================  ==============
1     user_done ("thanks, that's done")    ignored                     settled
2     user_question, unsent_draft,         ignored                     open
      report_back, put_off, awaits_user
3     assistant_offer (a result, then      ignored                     open
      "Want me to...?")
4     other                                any                         the model's
                                                                       reading
====  ===================================  ==========================  ==============

Row 4 leaves "open", "abandoned" and a missing status alone:
with no rule, the model's reading of the whole chat is the best we have.

When the decision differs from what the model said, the new status cites
the message that decided it and one flag says what changed and why. The
model's answer is never re-requested: the rule runs on stored answers.

Restart ticket 7 (15 Dec 2026) removed the old row 5 ("other", the model
said settled, and an open question cites the last exchange: open). On the
25-chat scorecard it fired in 4 chats and was wrong in all 4: the result had
been delivered, and the question it relied on was the model's own loose
end, not something the user was waiting on. The model's reading now stands.
The same ticket added ``awaits_user`` to row 2 and made row 3 "open" for
every unanswered offer (owner decision RS-10: an offer or options the user
never took up leave the chat open). Before, an offer after a delivered
result read as settled unless a late question said otherwise.

Talking points:
    - "Status is decided once, from how the whole chat ends, after the
      parts' questions are reconciled. Not part by part."
    - "A question from early in the chat can't keep a finished chat open.
      Only a question in the last exchange can."
"""

from __future__ import annotations

from collections.abc import Sequence

from knowledge_engine.digest.contract import ChatStatus, ConversationDigest, DigestFlag, DigestItem
from knowledge_engine.digest.ending import (
    ENDING_VERSION,
    STATUS_FOR,
    chat_ending,
    status_item,
)
from knowledge_engine.extraction.text import ExtractionMessage
from knowledge_engine.rendering.transcript import StoredConversation

# The status rules' version is the ending rules' version: the two are one rule set.
STATUS_VERSION = ENDING_VERSION


def decide_status(
    digest: ConversationDigest,
    messages: list[ExtractionMessage],
    conversation: StoredConversation,
    still_open: Sequence[DigestItem] = (),
) -> ConversationDigest:
    """The digest with its status decided by the rule table above.

    Args:
        digest: The merged, checked digest. Its ``status`` is the model's
            reading (from the last part, for a long chat).
        messages: The chat's active-path messages, in order.
        conversation: The stored chat (for the images a message carries).
        still_open: Every open question still open after reconciling. No
            rule reads it since restart ticket 7 removed the question rows;
            the parameter stays so callers don't change.

    Returns:
        The digest unchanged when the rules agree with the model or don't
        apply; otherwise with the new status, its citation and one flag.
    """
    found = chat_ending(messages, conversation)
    said = digest.status
    del still_open  # no row reads open questions since restart ticket 7; kept for callers
    wanted: ChatStatus | None = None
    by: ExtractionMessage | None = None
    why = ""
    if found.ending in STATUS_FOR:  # rows 1, 2 and 3 (row 4: no rule)
        wanted, by = STATUS_FOR[found.ending], found.message
        why = f"the chat ends with {found.ending.value}"
    if wanted is None or by is None or wanted is said:
        return digest
    item = status_item(wanted, by)
    if item is None:
        return digest
    before = said.value if said else "no status"
    flag = DigestFlag(
        field="status",
        index=0,
        reason=f"changed from {before} to {wanted.value}: {why} ({STATUS_VERSION})",
    )
    return digest.model_copy(
        update={"status": wanted, "status_item": item, "flags": (*digest.flags, flag)}
    )
