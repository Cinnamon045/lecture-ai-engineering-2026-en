## Exercise

<!-- Leave unfinished steps blank. Omit account IDs, emails, tokens, passwords and public app URLs. The STS ARN includes your email. Copy plan excerpts using the redacted command from STEP 3 item 5. -->

Paste the filtered plan from STEP 3 item 5.

- STEP 3 final plan line: `Plan: 36 to add, 0 to change, 0 to destroy.`
- STEP 3 block from `# aws_lambda_function.chat will be created` through the closing brace

```text
<paste the redacted block here>
```

- STEP 4 final apply line: `Apply complete! Resources: 36 added, 0 changed, 0 destroyed.`
- STEP 4 `cloudfront_distribution_id`: `E2ZW6A6STU120`
- STEP 5 unauthenticated API result (first curl line): `HTTP/2 401` with `x-amzn-errortype: UnauthorizedException`
- STEP 5 Lambda logs (filtered using the command in the exercise)

```text
2026-12-25T08:33:14 Using model: us.amazon.nova-lite-v1:0
2026-12-25T08:33:15 Bedrock response: {"output": {"message": {"content": [{"text": "LoRA (Low-Rank Adaptation) is a machine learning technique that allows large pre-trained models to be adapted to specific tasks with minimal adjustments, primarily by modifying only a small number of parameters."}], "role": "assistant"}}, "stopReason": "end_turn", "usage": {"inputTokens": 8, "outputTokens": 41, "totalTokens": 49, "cacheReadInputTokenCount": 0, "cacheWriteInputTokenCount": 0}}
2026-12-25T08:33:15 REPORT Duration: 2714.49 ms  Billed Duration: 3060 ms  Memory Size: 128 MB  Max Memory Used: 91 MB  Init Duration: 345.17 ms
```

- Observations and questions

  **The 401 is rejected before Lambda runs.** The response carries
  `x-amzn-errortype: UnauthorizedException` from API Gateway's Cognito authorizer, and
  no corresponding entry appears in the Lambda log group. So an unauthenticated request
  costs nothing beyond the gateway request itself — no Lambda execution, no Bedrock call.
  Auth placed at the entry point is a cost control as well as a security control.

  **The request reached a Singapore edge.** The curl response shows
  `via: ... cloudfront.net` and `x-amz-cf-pop: SIN2-P11`, although the API lives in
  us-east-1. The nearest CloudFront point of presence terminated the connection, which is
  the "display and delivery" tier from the lecture doing its job without my configuring
  anything about it.

  **The first call was a cold start.** `Init Duration: 345.17 ms` of a 2714 ms total.
  Billed duration was 3060 ms against 2714 ms actual, rounded up. This matters for the
  Advanced 2 latency comparison, where cold starts have to be excluded or they dominate
  the difference between versions.

  **Memory headroom is thin.** 91 MB used of 128 MB allocated.

  **The Bedrock permission is broader than the app needs.** In the plan,
  `aws_iam_role_policy.chat_lambda_bedrock` grants `bedrock:InvokeModel` and
  `bedrock:InvokeModelWithResponseStream` on `Resource = "*"`, so the Lambda may invoke
  any Bedrock model, not only the Nova Lite set in `MODEL_ID`. Understandable given how
  awkward Bedrock model ARNs are to enumerate, but it means the model restriction is
  enforced by application code rather than by IAM.

  **Storage is genuinely private.** The S3 bucket has `block_public_acls`,
  `block_public_policy`, `ignore_public_acls` and `restrict_public_buckets` all true, and
  CloudFront reads it through an Origin Access Control. The files are public only through
  CloudFront, never directly.

  **A timeout mismatch sits in the plan.** Lambda `timeout = 30` seconds, API Gateway
  `timeout_milliseconds = 29000`. The gateway gives up one second first, so a slow call
  surfaces as a gateway timeout rather than a Lambda one. Relevant before pointing the app
  at a slower external API in Advanced 1.

  **Question.** `publish = false` on the Lambda, so no numbered versions exist yet and the
  alias routing in Advanced 2 has nothing to point at. Does switching it to `true` create
  version 1 from the currently deployed code, or does it only start versioning from the
  next apply?

## Homework

<!-- Proceed in order and submit what you complete. -->

- Progress (Basic / Implementation / Advanced 1 / Advanced 2)
- Work performed
- Basic results (operation, access, architecture and monthly estimate)
- Where you used AI and what you verified yourself
- Observations and questions

### Implementation

- Change and reason
- Plan differences (final line and changed resources)
- Before/after results for the same question
- Rollback procedure and result

### Advanced 1

- Provider and model
- API details (authentication and request/response format)
- How the API key was provided (omit the key)
- Observed failure and evidence for its cause and fix
- Results (for example Lambda logs)
- Restoration before Advanced 2 (final plan line and `Using model:`)

### Advanced 2

<!-- Redact IDs and emails. Use the redacted STEP 3 command for plan excerpts. -->

- 2-1 criteria set before Green
- 2-1 Green change
- 2-1 final plan lines for alias, canary, switch and rollback
- 2-1 canary counts by version and observed differences
- 2-1 switch or rollback decision and reason
- 2-1 rollback time
- 2-1 drift after changing the alias outside Terraform and how you reconciled it
- 2-2 AI used and prompt
- 2-2 deployment report and decision
- 2-2 canary report and decision
- 2-2 switch report and decision
- 2-2 AI mistakes or rule violations and differences from 2-1

## Cleanup

<!-- Complete and push when done with AWS. If continuing beyond the deadline, record the planned cleanup date and update this section afterward. -->

- Cleanup status (done / scheduled, with date)
- Final `terraform destroy` line
- Final state bucket deletion line (redact the account ID)
