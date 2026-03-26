"""
Inngest alternative - submit a job with durable delivery.

Inngest needs event schemas, function configuration, and queue infrastructure.
AXME needs one intent.

Usage:
    pip install axme
    export AXME_API_KEY="your-key"
    python main.py
"""

import os
from axme import AxmeClient, AxmeClientConfig


def main():
    client = AxmeClient(
        AxmeClientConfig(api_key=os.environ["AXME_API_KEY"])
    )

    # Submit a job - replaces Inngest event + function + step configuration
    intent_id = client.send_intent(
        {
            "intent_type": "intent.jobs.process.v1",
            "to_agent": "agent://myorg/production/job-processor",
            "payload": {
                "job_id": "JOB-2026-1234",
                "job_type": "invoice_generation",
                "customer": "enterprise-corp",
                "params": {
                    "period": "2026-Q1",
                    "format": "pdf",
                },
            },
        }
    )
    print(f"Intent submitted: {intent_id}")

    # Observe lifecycle events in real time (SSE stream, no polling)
    print("Watching lifecycle...")
    for event in client.observe(intent_id):
        status = event.get("status", "")
        print(f"  [{status}] {event.get('event_type', '')}")
        if status in ("COMPLETED", "FAILED", "TIMED_OUT", "CANCELLED"):
            break

    # Fetch final state
    intent = client.get_intent(intent_id)
    print(f"\nFinal status: {intent['intent']['lifecycle_status']}")


if __name__ == "__main__":
    main()
