# AWS cloud engineering blueprint — not deployed

The CloudFormation template defines a separate AWS environment. It has not been applied, no AWS resources were created, and no AWS spending is authorized. **This topology is not guaranteed free**: an ALB, RDS, ElastiCache, Secrets Manager, ECS, logs, data transfer and snapshots are billable even when API/worker desired counts are zero.

## Architecture
- Two availability zones, internet-facing TLS load balancer, ECS Fargate API and background worker.
- API tasks have public egress to avoid NAT gateway cost, but security-group ingress is restricted to the ALB. Worker uses the same task security group and no public listener.
- PostgreSQL RDS and Redis ElastiCache use isolated data subnets, encrypted storage and TLS; database is not public.
- Secrets Manager generates runtime secrets and ECS injects them at task startup. IAM execution role is scoped to those secrets plus standard ECR/log permissions. No application AWS task role.
- Immutable ECR image digest, CloudWatch logs, target health checks, rollback circuit breaker and a 5xx alarm. Configure an alarm action before relying on notifications.
- Cost-conscious single-AZ RDS and one Redis node are deliberately not highly available; production use requires a separate resilience and budget review.

## Deployment sequence (future, only with explicit approval)
1. Confirm budget and region, create an ECR repository, build image via Docker, push and pin the resulting digest. Supply an existing ACM certificate and custom domain. Scan the image for dependencies and secrets.
2. Run CloudFormation validation and create a change set for review; apply only after approving expected costs. Both ECS desired counts start at zero.
3. Run a one-off ECS task with the API definition and command override `python -m agentflow.migrate` against the new DB. Verify that the RDS PostgreSQL version supports pgvector; arrange extension permission and run migration only on the intended database. Confirm migration success before starting the API.
4. Update the stack desired counts to 1 API and 1 worker, verify ALB HTTPS health and queue processing. Point the custom DNS name at the ALB and validate the public website. No cloud Ollama model is provisioned; configure an approved model separately.
5. Review logs, alarms, backup restore and rollback in a non-production environment. To retire the stack, explicitly disable RDS deletion protection and review snapshot retention and all associated costs first.

CI lints the CloudFormation template; this is static validation, not an AWS deploy or billing guarantee.
