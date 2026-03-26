/**
 * Inngest alternative - submit a job with durable delivery.
 *
 * Inngest needs event schemas, function configuration, and queue infrastructure.
 * AXME needs one intent.
 *
 * Usage:
 *   npm install @axme/axme
 *   export AXME_API_KEY="your-key"
 *   npx tsx main.ts
 */

import { AxmeClient } from "@axme/axme";

async function main() {
  const client = new AxmeClient({ apiKey: process.env.AXME_API_KEY! });

  // Submit a job - replaces Inngest event + function + step configuration
  const intentId = await client.sendIntent({
    intentType: "intent.jobs.process.v1",
    toAgent: "agent://myorg/production/job-processor",
    payload: {
      jobId: "JOB-2026-1234",
      jobType: "invoice_generation",
      customer: "enterprise-corp",
      params: {
        period: "2026-Q1",
        format: "pdf",
      },
    },
  });
  console.log(`Intent submitted: ${intentId}`);

  // Wait for completion - no polling, no webhooks, no queue
  const result = await client.waitFor(intentId);
  console.log(`Final status: ${result.status}`);
}

main().catch(console.error);
