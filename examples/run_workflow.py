#!/usr/bin/env python3
"""End-to-end example: ticket → workflow → production observation."""

from __future__ import annotations

import json
import sys
from pathlib import Path

# Make the package importable when run from the repo root
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from agentops.observability import metrics
from agentops.workflow import AgentWorkflow


def main() -> None:
    ticket = {
        "title": "Onboard Acme Corp WhatsApp",
        "goal": "Provision a WhatsApp channel and one utility template for Acme so they can send order updates.",
        "acceptance_criteria": [
            "Channel is ACTIVE and linked to the client WABA",
            "Template 'order_update' is created in PENDING_REVIEW status",
        ],
        "client_id": "acme_42",
        "constraints": [
            "dry_run only in staging",
            "business must already be verified",
        ],
        "out_of_scope": ["Marketing templates", "Phone number purchase"],
    }

    workflow = (
        AgentWorkflow("onboard_whatsapp")
        .add_step(
            "fetch_client_context",
            inputs={"client_id": "acme_42"},
            update_context_from=["client_id", "waba_id", "business_verified"],
        )
        .add_step(
            "provision_whatsapp_channel",
            inputs={
                "display_name": "Acme Orders",
                "phone_number": "+15551234567",
            },
            update_context_from=["channel_id"],
        )
        .add_step(
            "create_whatsapp_template",
            inputs={
                "name": "order_update",
                "category": "UTILITY",
                "language": "en",
                "body": "Your order {{1}} has shipped. Track: {{2}}",
                "client_id": "acme_42",
            },
        )
    )

    result = workflow.run(ticket=ticket)
    print(json.dumps(result, indent=2))
    print("\n--- metrics ---")
    print(json.dumps(metrics.summary(), indent=2))


if __name__ == "__main__":
    main()
