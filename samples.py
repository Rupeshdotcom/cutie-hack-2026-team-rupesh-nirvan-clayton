"""
samples.py - the OFFLINE SAMPLE MODE for the local demo.

SCRIPTED STAND-IN MODEL: the replies below are hand-written strings, not Gemini output.
They mirror the fake replies already proven in tests/test_offline.py (fake_review() with
action="READY_FOR_DRAFT", related=(), and FAKE_DRAFT). They are used ONLY to build the
offline sample page-state for the fictional case "evidence-present". No network, no API
keys, no real model call. This module never imports llm or public_sources, and must not
import server (server imports this module).
"""
import json

import agent
from case_model import load_fixture_case

SAMPLE_CASE_ID = "evidence-present"

# Mirrors tests/test_offline.py fake_review(action="READY_FOR_DRAFT", related=()).
SAMPLE_REVIEW = json.dumps({
    "denial_reason": {
        "summary": "Submitted materials lack the signed treatment-course record.",
        "source_id": "denial-fictional-1",
        "evidence_text": "The submitted materials do not contain a clinician-signed record",
    },
    "findings": [
        {"id": "f1", "statement": "The fictional policy excerpt requires a signed referral and treatment record.",
         "status": "supported", "explanation": "Policy text.",
         "sources": [{"source_id": "policy-fictional-1",
                      "evidence_text": "must include a clinician-signed referral and a clinician-signed record"}]},
        {"id": "f2", "statement": "A signed-referral fixture is supplied.", "status": "supported",
         "explanation": "Referral text.",
         "sources": [{"source_id": "referral-fictional-1", "evidence_text": "This fixture represents a signed referral."}]},
        {"id": "f3", "statement": "The packet contains a signed completion record.", "status": "supported",
         "explanation": "Record text.",
         "sources": [{"source_id": "record-present-1", "evidence_text": "with completion documented"}]},
        {"id": "f4", "statement": "Whether the record was in the original submission.", "status": "missing",
         "explanation": "Not stated.", "sources": []},
    ],
    "next_action": {"action": "READY_FOR_DRAFT", "reason": "Submission history unknown.",
                    "related_finding_ids": [],
                    "question": "Was this completion record included in the original submission?"},
    "limitations": ["Excerpt only; full contract not supplied."],
})

# Mirrors tests/test_offline.py FAKE_DRAFT.
SAMPLE_DRAFT = json.dumps({
    "status": "needs_review",
    "draft_text": "Please reconsider request DEMO-001. [PLACEHOLDER: original submission contents]",
    "assertions": [{"text": "A signed completion record is available for review.", "finding_ids": ["f3"]}],
    "missing_before_send": [{"item": "Submission history", "affected_statement": "Whether the record was sent before"}],
    "review_notes": ["Draft for review. Not submitted."],
})


def scripted_ask():
    """A stand-in for ask_gemini: the review JSON on the first call, the draft JSON on the second."""
    replies = [SAMPLE_REVIEW, SAMPLE_DRAFT]
    calls = []

    def ask(prompt, instructions=None, json_mode=False):
        calls.append(prompt)
        return replies[min(len(calls), len(replies)) - 1]
    return ask


def no_retrieve(url):
    """Never called: the scripted review proposes READY_FOR_DRAFT, not a retrieval."""
    raise RuntimeError("The offline sample does not retrieve public pages.")


def build_sample_case():
    """A fresh evidence-present case, reviewed and drafted with the scripted stand-in model."""
    case = load_fixture_case(SAMPLE_CASE_ID)
    ask = scripted_ask()
    agent.run_review(case, ask=ask, retrieve=no_retrieve, log=lambda _: None)
    agent.generate_draft(case, ask=ask)
    return case
