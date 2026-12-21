# Holy Children School website (AWS)

The first official website for Holy Children School, Hassan (Saraswathi Education Trust):
notices, academic calendar, searchable previous years' question papers, and an admissions enquiry form,
in English and Kannada.

## Architecture
- **S3** (private, Versioning on) stores pages, photos and PDFs
- **CloudFront** with **Origin Access Control** serves them over HTTPS from edge locations in India
- **API Gateway (HTTP API)** with throttling is the door for search and enquiries
- **Lambda** x3: `indexer` (S3 event -> DynamoDB), `search`, `enquiry`
- **DynamoDB** table `Papers` (partition key `cls`, sort key `sk` = `subject#year#exam#kind`), PITR on
- **SES** emails enquiries to the school
- **GitHub Actions** deploys `site/` on every push, using OIDC (no stored AWS keys)
- **CloudWatch** keeps the Lambda logs; **AWS Budgets** alerts on spend

## Adding a question paper
Upload to `s3://<bucket>/papers/class-<n>/<subject>/<year>-<exam>.pdf`
(answer key: add `-answers` before `.pdf`). The indexer adds it to search automatically.

## Results
- Monthly cost: $___
- Papers available: ___
- Searches per month: ___
