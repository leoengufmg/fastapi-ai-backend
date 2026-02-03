# AWS Deployment Notes

## Services
- API Gateway: public HTTP entry
- Cognito: user pools for production-grade auth (future work)
- ECS + ECR: container hosting and image registry
- RDS: managed Postgres
- Bedrock: LLM inference
- Lambda: async jobs / webhooks (optional)

## Suggested Flow
1. Build and push image to ECR
2. Create ECS task definition for the API container
3. Attach to ECS service behind ALB or API Gateway
4. Use RDS for Postgres and inject `DATABASE_URL`
5. Configure Bedrock permissions via IAM role