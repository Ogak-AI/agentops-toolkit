#!/usr/bin/env python3
"""Show the review agent catching missing context and weak checks."""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from agentops.agents.review_agent import ReviewAgent


def main() -> None:
    reviewer = ReviewAgent()

    # Bad plan – no context, unknown skill, missing verification
    bad_plan = {
        "steps": [
            {"skill": "provision_whatsapp_channel"},
            {"skill": "nonexistent_skill"},
            {"skill": "create_whatsapp_template"},
        ]
    }
    empty_context = {"client_id": "acme_42"}  # missing waba_id, business_verified

    report = reviewer.review_plan(bad_plan, empty_context)
    print("=== BAD PLAN REVIEW ===")
    print(json.dumps(report.model_dump(), indent=2))

    # Good plan – context is complete
    good_plan = {
        "steps": [
            {"skill": "provision_whatsapp_channel"},
            {"skill": "create_whatsapp_template"},
        ]
    }
    good_context = {
        "client_id": "acme_42",
        "waba_id": "waba_acme_42",
        "business_verified": True,
    }

    report2 = reviewer.review_plan(good_plan, good_context)
    print("\n=== GOOD PLAN REVIEW ===")
    print(json.dumps(report2.model_dump(), indent=2))


if __name__ == "__main__":
    main()
