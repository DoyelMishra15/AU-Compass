# AWS deployment pathway (not deployed)

The prototype is local-first. No AWS account, credentials, Bedrock model access, quotas or service approvals are assumed, and this package creates no AWS resources.

If the organisers issue access, the supplied December 13 AUreka User Guide governs the sandbox:

- Sign in only through AWS IAM Identity Center with MFA; use AWS CLI v2 `aws configure sso` and short-lived role credentials. Do not create access keys, IAM users or console passwords.
- Use Asia Pacific (Mumbai), `ap-south-1`, for regional resources. Check the region restriction and service-specific exceptions with organisers before deploying.
- The guide states a USD 100 total team budget, with notifications at USD 15, 30, 50, 80 and 90; the account is suspended at USD 100. Billing data may lag by hours, so target well below USD 90 and check spend twice daily.
- Prefer serverless/on-demand Lambda, API Gateway, DynamoDB on-demand, S3 and Bedrock on-demand. Do not use Bedrock provisioned throughput or model customisation/fine-tuning.
- Avoid NAT Gateways, OpenSearch Serverless, EKS, SageMaker endpoints/notebooks, idle load balancers, unused public IPv4 addresses, and provisioned clusters unless organisers approve a costed exception. The guide warns these can consume the budget while idle.
- Use IAM roles with least privilege. Put secrets in Parameter Store SecureString or Secrets Manager. Keep S3 private and block public access.
- Use only synthetic or public content. Never upload real customer, bank or personal data.
- Tag resources `Owner=<your name>` and `Project=AUCompass`; set short CloudWatch log retention (3–7 days as suggested in the guide); stop/delete resources after each session.
- Do not run load tests or scans against systems you do not own. The included load-test helper refuses non-loopback targets.

## Suggested low-cost pathway

API Gateway HTTP API -> Lambda (FastAPI adapter/Mangum, after a packaging test) -> small in-process retrieval index from S3 snapshots or DynamoDB metadata -> Bedrock on-demand only after model access and quotas are confirmed. Use an SQS queue/EventBridge schedule only if the organisers approve the service and cost. Do not provision an always-on search cluster for the hackathon. A larger bank production deployment may use managed Postgres/pgvector or a bank-approved vector service, but that is outside this sandbox-cost recommendation.

## Before any AWS deployment

1. Confirm the account and role were issued to you and run `aws sts get-caller-identity --profile <your-profile>` after SSO.
2. Confirm Bedrock model access, region, model ID, quota and allowed use case with organisers; do not assume the ChatGPT API or external STT is approved.
3. Obtain written permission for the exact crawler host/path scope and audio-processing route.
4. Review the price for each service and use a short-lived deployment.
5. Delete resources and secrets at the end, following the manual's clean-up list.
