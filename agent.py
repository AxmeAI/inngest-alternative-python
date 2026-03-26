"""
Job processor agent - processes jobs with durable delivery.

Listens for intents via SSE. Simulates invoice generation
and resumes with generation results.

Usage:
    export AXME_API_KEY="<agent-key>"
    python agent.py
"""

import os
import sys
import time

sys.stdout.reconfigure(line_buffering=True)

from axme import AxmeClient, AxmeClientConfig


AGENT_ADDRESS = "inngest-alt-processor-demo"


def handle_intent(client, intent_id):
    """Process a job - simulate invoice generation."""
    intent_data = client.get_intent(intent_id)
    intent = intent_data.get("intent", intent_data)
    payload = intent.get("payload", {})
    if "parent_payload" in payload:
        payload = payload["parent_payload"]

    job_id = payload.get("job_id", "unknown")
    job_type = payload.get("job_type", "unknown")
    customer = payload.get("customer", "unknown")
    params = payload.get("params", {})

    print(f"  Job ID: {job_id}")
    print(f"  Type: {job_type}")
    print(f"  Customer: {customer}")

    # Step 1: Validate job parameters
    print(f"  [1/3] Validating job parameters...")
    time.sleep(1)

    # Step 2: Generate invoice
    period = params.get("period", "unknown")
    fmt = params.get("format", "pdf")
    print(f"  [2/3] Generating {fmt} invoice for {period}...")
    time.sleep(2)

    # Step 3: Upload artifact
    print(f"  [3/3] Uploading invoice artifact...")
    time.sleep(1)

    result = {
        "action": "complete",
        "job_id": job_id,
        "invoice_url": f"https://storage.example.com/invoices/{customer}/{period}.{fmt}",
        "pages": 12,
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }

    client.resume_intent(intent_id, result)
    print(f"  Invoice generated: {result['invoice_url']}")
    print(f"  Pages: {result['pages']}")


def main():
    api_key = os.environ.get("AXME_API_KEY", "")
    if not api_key:
        print("Error: AXME_API_KEY not set.")
        print("Run the scenario first: axme scenarios apply scenario.json")
        print("Then get the agent key from ~/.config/axme/scenario-agents.json")
        sys.exit(1)

    client = AxmeClient(AxmeClientConfig(api_key=api_key))

    print(f"Agent listening on {AGENT_ADDRESS}...")
    print("Waiting for intents (Ctrl+C to stop)\n")

    for delivery in client.listen(AGENT_ADDRESS):
        intent_id = delivery.get("intent_id", "")
        status = delivery.get("status", "")

        if not intent_id:
            continue

        if status in ("DELIVERED", "CREATED", "IN_PROGRESS"):
            print(f"[{status}] Intent received: {intent_id}")
            try:
                handle_intent(client, intent_id)
            except Exception as e:
                print(f"  Error processing intent: {e}")


if __name__ == "__main__":
    main()
