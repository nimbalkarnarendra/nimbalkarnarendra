## **UPDATED PROMPT: AWS Architecture WITH API GATEWAY**

```
Create an AWS Financial Transaction Data Platform Architecture Diagram with:

═══════════════════════════════════════════════════════════════════

SOURCES (Top Layer):
├─ PUSH/WEBHOOK SOURCES:
│  ├─ Payment Gateway (Real-time transactions)
│  └─ Compliance Feed (Real-time alerts)
│
├─ PULL/BATCH SOURCES:
│  ├─ Bank Transfer API (Every 15 min)
│  ├─ Legacy Accounting DB (CDC, hourly)
│  └─ Partner SFTP (Daily file drops)
│
└─ HISTORICAL SOURCES:
   └─ Archive System (Quarterly bulk import)

═══════════════════════════════════════════════════════════════════

SECURE INGESTION LAYER (NEW - API GATEWAY):

┌─────────────────────────────────────────────────────────────┐
│ AWS API GATEWAY (Secure Entry Point)                       │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│ STREAMING ENDPOINT: /transactions/stream (POST)            │
│ ├─ Authentication: API Key + OAuth2 / Mutual TLS          │
│ ├─ Request validation (JSON schema)                       │
│ ├─ Rate limiting: 10K req/sec per source                 │
│ ├─ Authorization: IAM roles per source                    │
│ ├─ Encryption: TLS 1.2+, VPC endpoint support            │
│ ├─ Logging: Full request/response to CloudWatch          │
│ ├─ Integration: → AWS Lambda (async → Firehose)         │
│ └─ Response: 202 Accepted (async queuing)                │
│                                                             │
│ BATCH ENDPOINT: /transactions/batch (POST)                │
│ ├─ Authentication: API Key + IP Whitelist                │
│ ├─ Large payload support (100MB max)                      │
│ ├─ Multipart upload for files                            │
│ ├─ Integration: → AWS Lambda (parse → S3 staging)       │
│ └─ Response: 202 + batch_id for tracking                │
│                                                             │
│ WEBHOOK VERIFICATION: /validate-webhook (POST)            │
│ ├─ HMAC signature validation                             │
│ ├─ Timestamp verification (replay attack prevention)      │
│ ├─ Return: 200 OK + webhook_secret                       │
│ └─ Integration: → AWS Lambda (crypto validation)         │
│                                                             │
│ HEALTH CHECK: /health (GET)                              │
│ ├─ Returns: Status, latency, queue depth                 │
│ ├─ Used by source systems for routing                    │
│ └─ Integration: → CloudWatch metrics                     │
│                                                             │
└─────────────────────────────────────────────────────────────┘

API GATEWAY SECURITY FEATURES:
├─ API Keys: Track per-source quota
├─ IAM Authentication: AWS Signature V4
├─ OAuth2: For third-party integrations
├─ Mutual TLS (mTLS): Certificate-based auth
├─ Web ACL (WAF): Block malicious traffic
├─ VPC Endpoint: Private connectivity (no internet)
├─ Throttling: Protect against DDoS
├─ Request/Response validation: Schema enforcement
├─ CORS: Restrict cross-origin calls
├─ Logging: CloudTrail + CloudWatch Logs
└─ Encryption: End-to-end TLS

═══════════════════════════════════════════════════════════════════

FLOW 1: SECURE STREAMING (Real-time Push via API Gateway)

Payment Gateway / Compliance Feed
        │ HTTPS POST to API Gateway
        │ Payload: {tx_id, amount, timestamp, ...}
        │ Headers: Authorization: Bearer <token>
        │          X-API-Key: <source-api-key>
        │          X-Signature: HMAC-SHA256(payload)
        ▼
┌──────────────────────────────┐
│ AWS API Gateway              │
│ Endpoint: /transactions/     │
│ stream                       │
├──────────────────────────────┤
│ 1. Validate signature (HMAC) │
│ 2. Check rate limit          │
│ 3. Authorize source (IAM)    │
│ 4. Validate JSON schema      │
│ 5. Log request (CloudTrail)  │
└────────────┬─────────────────┘
             │ Return 202 Accepted
             ▼ Integration: Lambda
┌──────────────────────────────┐
│ Lambda: api-gateway-handler  │
│ (Async)                      │
├──────────────────────────────┤
│ 1. Parse request body        │
│ 2. Add metadata:             │
│    • timestamp               │
│    • source_system           │
│    • request_id              │
│ 3. Enrich with context       │
│ 4. Publish to Firehose       │
│ 5. Return 202 (async)        │
└────────────┬─────────────────┘
             │
             ▼
┌──────────────────────────────┐
│ AWS Firehose                 │
│ Delivery Stream:             │
│ financial-transactions       │
├──────────────────────────────┤
│ • Buffering: 60s or 128MB    │
│ • Transform: Lambda          │
│ • Format: Parquet (Snappy)   │
│ • Compression: Snappy        │
└────────────┬─────────────────┘
             │
             ▼
    S3 BRONZE (Raw):
    /source=payment_gateway/
    /dt=2024-08-18/
    /hour=14/
    /part-00001.parquet
        │
        ├─ EventBridge trigger
        │
        ▼
┌──────────────────────────────┐
│ Lambda: real-time-parser     │
│ (Async, <2 min)              │
├──────────────────────────────┤
│ • Validate schema            │
│ • Check duplicate (Redis)    │
│ • Enrich data                │
│ • Risk scoring               │
│ • PII detection              │
└────────────┬─────────────────┘
             │
             ▼
    Amazon Kinesis Stream
    (24-hr buffer, multi-consumer)
        │
        ├─ Consumer 1: Payment Processor
        ├─ Consumer 2: Analytics
        └─ Consumer 3: Compliance Audit

═══════════════════════════════════════════════════════════════════

FLOW 2: SECURE BATCH (Scheduled Pull via API Gateway + Lambda)

EventBridge Cron (Every 15 min)
        │ Trigger
        ▼
┌──────────────────────────────┐
│ Lambda: batch-api-fetcher    │
├──────────────────────────────┤
│ 1. Retrieve credentials from  │
│    AWS Secrets Manager       │
│ 2. Get API key: source_creds │
│ 3. Call source API with auth:│
│    GET https://bank-api.com/ │
│    /transactions?since=...   │
│    Headers:                  │
│    Authorization: Bearer ... │
│    User-Agent: AWS/Financial │
│ 4. Validate response         │
│ 5. Handle pagination         │
│ 6. Convert to Parquet        │
└────────────┬─────────────────┘
             │
             ▼
    S3 RAW STAGING:
    /batch/bank_api/
    /2024-08-18/
    /part-00001.parquet
        │
        ├─ (Alternative: Use API Gateway as proxy)
        │
        │  ┌──────────────────────────────┐
        │  │ API Gateway (Optional)       │
        │  │ /proxy/bank-api/*            │
        │  ├──────────────────────────────┤
        │  │ • Forward auth tokens        │
        │  │ • Log all requests           │
        │  │ • Rate limit: 1000 req/min   │
        │  │ • Cache responses            │
        │  │ • Transform payloads         │
        │  └──────────────────────────────┘
        │
        ▼
    Step Functions Orchestration
        │
        ▼
    Glue Jobs (Dedup, Validate, Standardize)
        │
        ▼
    S3 STANDARDIZED (Silver)

═══════════════════════════════════════════════════════════════════

FLOW 3: SECURE HISTORICAL (Quarterly Bulk via Presigned URL)

Archive System Owner
        │ Request: "Please ingest Q2 archive"
        │
        ▼
┌──────────────────────────────┐
│ Lambda: presigned-url-        │
│ generator                    │
├──────────────────────────────┤
│ 1. Verify requestor (IAM)    │
│ 2. Create presigned S3 URL   │
│    (valid for 24 hours)      │
│ 3. Limited to specific path: │
│    /archive-uploads/2024-Q2/ │
│ 4. Return URL to requestor   │
│ 5. Log: who, when, what      │
└────────────┬─────────────────┘
             │ Email URL (HTTPS link)
             │
Archive System (External)
        │ Upload to S3 via presigned URL
        │ POST HTTPS with file
        │ (No AWS credentials needed)
        │
        ▼
    S3 ARCHIVE STAGING:
    /archive-uploads/2024-Q2/
    /Q2_2024_transactions.parquet
        │
        ├─ S3 event trigger
        │
        ▼
    Glue Parallel Load Job
    (100 DPU, 15-20 min)
        │
        ▼
    S3 BRONZE + STANDARDIZE

═══════════════════════════════════════════════════════════════════

API GATEWAY SECURITY ARCHITECTURE:

┌─────────────────────────────────────────────────────────────┐
│ AWS WAF (Web Application Firewall)                          │
├─────────────────────────────────────────────────────────────┤
│ • Block SQL injection attempts                              │
│ • Block XSS payloads                                        │
│ • Geo-blocking (if needed)                                  │
│ • Bot protection                                            │
│ • DDoS mitigation (AWS Shield)                              │
└────────────┬────────────────────────────────────────────────┘
             │
             ▼
┌─────────────────────────────────────────────────────────────┐
│ AWS API Gateway                                              │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│ Layer 1: Transport Security                                │
│ ├─ TLS 1.2+ enforcement                                    │
│ ├─ Custom domain (https://api.financial-platform.com)     │
│ ├─ AWS Certificate Manager (free SSL)                     │
│ └─ VPC Endpoint (PrivateLink, no internet exposure)        │
│                                                             │
│ Layer 2: Authentication                                    │
│ ├─ API Key (per-source tracking)                          │
│ ├─ IAM Roles (AWS Signature V4)                           │
│ ├─ OAuth2/OpenID Connect (third-party)                    │
│ ├─ Mutual TLS (certificate-based)                         │
│ └─ Lambda Authorizer (custom logic)                       │
│                                                             │
│ Layer 3: Request Validation                               │
│ ├─ Content-Type: application/json                         │
│ ├─ JSON Schema validation                                 │
│ ├─ Size limits (100KB-100MB)                              │
│ ├─ Required headers (X-API-Key, Authorization)            │
│ └─ Payload signature verification (HMAC-SHA256)           │
│                                                             │
│ Layer 4: Rate Limiting & Throttling                       │
│ ├─ Per API Key: 10,000 req/sec                            │
│ ├─ Per source: 1,000 req/min (batch)                      │
│ ├─ Burst: 5,000 req/sec (15 sec window)                   │
│ ├─ Action on limit: Return 429 (Too Many Requests)        │
│ └─ Tracking: CloudWatch metrics                           │
│                                                             │
│ Layer 5: Logging & Monitoring                             │
│ ├─ Full request/response logs (CloudWatch)                │
│ ├─ CloudTrail: API calls + who/when/what                  │
│ ├─ Access logs: S3 + analysis via Athena                  │
│ ├─ Metrics: Latency, error rate, throttle events          │
│ └─ Alerts: SNS on suspicious patterns                     │
│                                                             │
└────────────┬────────────────────────────────────────────────┘
             │
             ▼
┌─────────────────────────────────────────────────────────────┐
│ Lambda Integration                                          │
├─────────────────────────────────────────────────────────────┤
│ • Parse + validate                                          │
│ • Enrich with context                                       │
│ • Async publish to Firehose/SQS                            │
│ • Error handling + retry                                    │
│ • CloudWatch logging                                        │
└────────────┬────────────────────────────────────────────────┘
             │
             ▼
┌─────────────────────────────────────────────────────────────┐
│ Downstream (Firehose / SQS / S3)                           │
├─────────────────────────────────────────────────────────────┤
│ • Encryption at rest (KMS)                                  │
│ • Encryption in transit (TLS)                               │
│ • Audit trail (CloudTrail)                                  │
│ • Data Lake (Bronze/Silver/Gold)                            │
└─────────────────────────────────────────────────────────────┘

═══════════════════════════════════════════════════════════════════

API GATEWAY EXAMPLE: REQUEST/RESPONSE

REQUEST (From Payment Gateway):
─────────────────────────────────
POST https://api.financial-platform.com/transactions/stream HTTP/1.1
Host: api.financial-platform.com
Content-Type: application/json
Authorization: Bearer eyJhbGciOiJIUzI1NiIs...
X-API-Key: pk_live_abc123xyz789
X-Signature: HMAC-SHA256(timestamp + payload)
X-Request-ID: 550e8400-e29b-41d4-a716-446655440000
X-Timestamp: 2024-08-18T14:30:45Z

{
  "transaction_id": "TXN20240818001",
  "amount": 250.50,
  "currency": "USD",
  "timestamp": "2024-08-18T14:30:00Z",
  "sender_account": "ACC123456",
  "recipient_account": "ACC789012",
  "sender_name": "John Doe",
  "sender_email": "john@example.com",
  "reference": "Invoice #12345"
}

GATEWAY VALIDATION:
───────────────────
✓ TLS 1.2+: PASS
✓ API Key valid: pk_live_abc123xyz789 (Payment Gateway account)
✓ Signature verified: HMAC matches
✓ Rate limit: 2/10000 req/sec used
✓ Schema valid: All required fields present
✓ Size: 450 bytes (< 100KB limit)
✓ Headers present: Authorization, X-API-Key, X-Signature

RESPONSE (202 Accepted):
───────────────────────
HTTP/1.1 202 Accepted
Content-Type: application/json
X-Request-ID: 550e8400-e29b-41d4-a716-446655440000
X-Processing-Time: 125ms

{
  "status": "accepted",
  "message": "Transaction queued for processing",
  "batch_id": "BATCH_20240818_143000_001",
  "request_id": "550e8400-e29b-41d4-a716-446655440000",
  "estimated_processing_time_seconds": 120,
  "tracking_url": "https://api.financial-platform.com/status/550e8400..."
}

FAILURE CASE (Unauthorized):
────────────────────────────
HTTP/1.1 401 Unauthorized
Content-Type: application/json

{
  "error": "Unauthorized",
  "code": "INVALID_SIGNATURE",
  "message": "Signature verification failed",
  "details": "HMAC mismatch: expected XYZ, got ABC",
  "timestamp": "2024-08-18T14:30:45Z"
}

ACTION: Log + Alert + Notify source + CloudTrail audit

═══════════════════════════════════════════════════════════════════

DATA LAKE - 3 LAYERS (After API Gateway Processing):

BRONZE (Raw/Immutable):
├─ S3: s3://financial-lake-raw/
├─ Format: Parquet + Snappy (35% compression)
├─ Partitions: source/dt/hour
├─ Retention: 7 years
├─ Encryption: SSE-S3 or KMS
├─ Access: IAM roles only
├─ Glue Catalog: Auto-indexed
└─ Audit: CloudTrail logs all access

SILVER (Standardized):
├─ S3: s3://financial-lake-standardized/
├─ After Glue Jobs:
│  ├─ Deduplication (Window function)
│  ├─ Type casting (string → decimal)
│  ├─ PII masking (account numbers)
│  ├─ Data validation (99% pass rate)
│  └─ Enrichment (customer data join)
├─ Partitions: source/dt/tx_type/status
├─ Retention: 7 years
├─ Encryption: KMS (PII encrypted)
└─ Glue Catalog: Schema versioning

GOLD (Curated):
├─ Analytics Layer:
│  ├─ S3: s3://financial-lake-curated/analytics/
│  ├─ Aggregations: Daily summaries, hourly metrics
│  ├─ PII: Fully anonymized (hashed IDs, no account numbers)
│  ├─ Partitions: dt/currency/tx_type
│  ├─ Retention: 2 years
│  └─ Consumers: QuickSight (dashboards), Athena (SQL)
│
└─ Payments Layer:
   ├─ S3: s3://financial-lake-curated/payments/
   ├─ Format: JSON + DynamoDB
   ├─ Freshness: <5 minutes (real-time)
   ├─ Contents: Ready-to-execute transactions
   ├─ Partition: dt/status/priority
   └─ Consumers: Payment processor (SQS queue)

═══════════════════════════════════════════════════════════════════

PROCESSING LAYER (After API Gateway):

Step Functions Orchestration:
├─ Workflow: Ingest → Validate → Transform → Quality → Publish
├─ Parallel Execution: Dedup + Standardize + Enrich
├─ Error Handling: Retry 2x, then DLQ
├─ Duration: 15-45 minutes per batch
└─ Monitoring: CloudWatch + SNS alerts

Glue Jobs (PySpark):
├─ Job 1: Deduplication
│  └─ Window function on tx_id
│  └─ Keep latest by timestamp
│  └─ DPU: 10, Timeout: 30 min
│
├─ Job 2: Standardization
│  ├─ Rename fields (bank_tx_id → transaction_id)
│  ├─ Type casting (string → decimal)
│  ├─ Date normalization
│  ├─ Null handling
│  ├─ Data validation (99% pass)
│  ├─ PII masking
│  ├─ Enrichment (customer join)
│  └─ DPU: 10, Timeout: 30 min
│
├─ Job 3: Analytics Aggregation
│  ├─ Daily summaries (SUM, COUNT, AVG)
│  ├─ Customer aggregates
│  ├─ PII anonymization (hashing)
│  └─ DPU: 15, Timeout: 45 min
│
└─ Job 4: Quality Checks (Great Expectations)
   ├─ Schema compliance
   ├─ Type validation
   ├─ Null checks
   ├─ Range validation (amount: 0.01-10M)
   ├─ Referential integrity
   ├─ Business rule validation
   └─ Action: FAIL → DLQ + Alert

Lambda Functions:
├─ api-gateway-handler: Parse + enrich → Firehose
├─ real-time-parser: Kinesis stream → DynamoDB + SQS
├─ payment-execution-publisher: S3 → Payment system
└─ data-quality-monitor: Metrics + alerts

═══════════════════════════════════════════════════════════════════

CONSUMPTION LAYER:

Analytics:
├─ Amazon Athena
│  └─ Query: S3 Gold analytics layer
│  └─ SQL: "SELECT SUM(amount) FROM daily_summary WHERE dt='2024-08-18'"
│  └─ Cost: $0.005 per GB scanned (Parquet optimized)
│  └─ Users: Finance, compliance, product teams
│
├─ Amazon QuickSight
│  └─ Dashboards: Transaction trends, daily KPIs
│  └─ Connected: Athena + S3 curated
│  └─ Users: 50-200 business users
│  └─ Refresh: Hourly
│
└─ Amazon Redshift (Optional)
   └─ For: Complex joins, sub-second OLAP
   └─ Cost: $1K+/month (minimum)
   └─ Size: 50GB curated data → redshift

Payments Execution:
├─ DynamoDB Table: payments_ready
│  └─ Read: <10ms per transaction
│  └─ TTL: 30 days (auto-cleanup)
│  └─ Scaling: On-demand auto-scale
│
├─ SQS Queue: payment_processor
│  └─ Visibility timeout: 60 sec
│  └─ DLQ: payment_processor_dlq
│  └─ Max retry: 3 attempts
│
└─ Payment Execution System (External)
   └─ Subscribe to SQS
   └─ Execute transfer
   └─ Send receipt → SNS

═══════════════════════════════════════════════════════════════════

CROSS-CUTTING: SECURITY, GOVERNANCE, MONITORING

SECURITY (Multiple Layers):
├─ Layer 1: Network (VPC Endpoints, PrivateLink)
├─ Layer 2: Transport (TLS 1.2+, mTLS)
├─ Layer 3: Authentication (API Key, IAM, OAuth2)
├─ Layer 4: Authorization (Lake Formation row/column)
├─ Layer 5: Encryption (KMS at rest, TLS in transit)
├─ Layer 6: PII Protection (Detection → Mask → Anonymize)
├─ Layer 7: Audit (CloudTrail + VPC Flow Logs)
└─ Layer 8: Access Control (Secrets Manager for credentials)

GOVERNANCE:
├─ AWS Glue Catalog: Centralized metadata
│  └─ Tables: transactions_raw, _standardized, _curated_analytics
│  └─ Column lineage: Source → Transformation → Output
│  └─ Schema versioning (v1.0, v1.1, v2.0)
│
├─ AWS DataZone (Recommended):
│  └─ Data discovery & cataloging
│  └─ Asset publishing/subscription
│  └─ Business glossary mapping
│  └─ Cost: $0.10 per asset/month
│
└─ Lake Formation:
   ├─ Row-level: WHERE customer_id = ${aws:username}
   ├─ Column-level: Hide PII from analysts
   ├─ Access audit: All queries logged
   └─ Governance workflows: Data steward approval

MONITORING & OBSERVABILITY:
├─ CloudWatch:
│  ├─ Metrics: Transactions ingested, latency, quality score
│  ├─ Logs: All Lambda, Glue, API Gateway logs
│  ├─ Dashboards: Real-time pipeline status
│  └─ Alarms: Quality <95%, Latency >30min, SLA breach
│
├─ CloudTrail:
│  ├─ Audit: ALL API calls (S3, Glue, Lambda, IAM)
│  ├─ Retention: 1 year + archive to Glacier
│  ├─ Analysis: Athena queries on CloudTrail logs
│  └─ Compliance: PCI-DSS, GDPR evidence
│
├─ X-Ray (Optional):
│  ├─ Distributed tracing: Lambda → Firehose → S3
│  ├─ Service map: Visual dependency graph
│  ├─ Latency analysis: Identify bottlenecks
│  └─ Cost: $0.50/M trace segments
│
└─ VPC Flow Logs:
   ├─ Network traffic: S3, Glue, Lambda communication
   ├─ Anomaly detection: Unusual data exfiltration
   ├─ Storage: CloudWatch Logs + S3
   └─ Analysis: Athena queries

═══════════════════════════════════════════════════════════════════

KEY METRICS & TARGETS:

Data Volume:
├─ Streaming: 600 GB/day (40%)
├─ Batch: 4.3 TB/day (60%)
└─ Total: ~5 TB/day operational

Latency:
├─ Streaming (API Gateway → S3): 1-2 minutes
├─ Batch (Pull → Standardized): 15-45 minutes
├─ Payment Ready: <5 minutes
└─ Analytics: 1 hour refresh

Availability:
├─ SLA: 99.9% (8.7 hours/year downtime)
├─ Auto-scaling: 1-10M transactions/day
├─ Fault tolerance: Automatic retries + DLQ

Compliance:
├─ PCI-DSS Level 3 (payment card data protection)
├─ GDPR (PII anonymization for analytics)
├─ 7-year retention (regulatory requirement)
└─ Full audit trail (CloudTrail + VPC Flow Logs)

Cost:
├─ S3 Storage: $150-200/month
├─ Glue Jobs: $2,000-3,000/month
├─ Lambda: $500-800/month
├─ Athena Queries: $400-600/month
├─ DynamoDB: $200-300/month
├─ Firehose: $200-300/month
├─ API Gateway: $100-150/month
├─ CloudWatch: $100-150/month
└─ TOTAL: $3,600-5,350/month (60% cheaper than Redshift)

═══════════════════════════════════════════════════════════════════

COLORS & VISUAL GUIDANCE:

AWS Orange (#FF9900): 
├─ API Gateway entry points
├─ Security boundaries
└─ Data flow arrows

AWS Blue (#233F3E):
├─ AWS services (Firehose, Glue, Lambda, etc.)
└─ Core components

Light Gray (#F0F0F0):
├─ Data storage (S3 layers)
└─ Intermediate buffers

Green (#00A84F):
├─ Validated/approved data
└─ Quality checks PASS

Red (#DC143C):
├─ Error handling
├─ Dead-letter queues
└─ Quality checks FAIL

Purple (#6C2FB5):
├─ Monitoring components
└─ Observability

═══════════════════════════════════════════════════════════════════
```

---

## **WHAT'S NEW IN THIS VERSION:**

✅ **API Gateway** as primary ingestion security layer
✅ **Request/Response validation** with JSON schema
✅ **API Keys & OAuth2** for source authentication
✅ **HMAC signature verification** (replay attack protection)
✅ **Rate limiting** (10K req/sec per source)
✅ **Presigned URLs** for secure bulk uploads
✅ **Mutual TLS (mTLS)** for certificate-based auth
✅ **AWS WAF** integration for DDoS protection
✅ **VPC Endpoints** for private connectivity
✅ **Request/Response logging** to CloudWatch + S3
✅ **Lambda integration** after API Gateway validation
✅ **Error handling** (401, 429, 400 responses)
✅ **Async processing** (202 Accepted pattern)

---

## **UPDATED DIAGRAM FLOW:**

```
Sources (Push/Pull/Batch)
    ↓
API Gateway (Secure entry point + Validation)
├─ WAF (DDoS protection)
├─ TLS 1.2+ (encryption)
├─ API Key/OAuth2/mTLS (authentication)
├─ JSON Schema validation
├─ Rate limiting
├─ CloudTrail logging
    ↓
Lambda (Async processor)
├─ Parse validated payload
├─ Enrich with metadata
├─ Add tracking fields
    ↓
Firehose / SQS / S3
    ↓
Data Lake (Bronze → Silver → Gold)
    ↓
Analytics / Payments
```

---

## **FOR YOUR INTERVIEW:**

When presenting this, emphasize:

> *"**API Gateway acts as the secure front door** for all data sources. We authenticate every request using API keys, IAM roles, or mutual TLS certificates. Each source has rate limits—10K requests per second—preventing any single source from overwhelming the pipeline.*
>
> *Every payload is validated against a JSON schema before processing. Signatures are verified using HMAC to prevent replay attacks. All requests are logged to CloudTrail for compliance audits.*
>
> *The gateway is protected by AWS WAF, which blocks SQL injection, XSS, and DDoS attacks. For batch uploads, we generate presigned URLs valid for 24 hours, so sources don't need AWS credentials.*
>
> *After validation, Lambda processes the payload asynchronously (202 Accepted), and it flows into Firehose or SQS for downstream processing. Failed requests go to a dead-letter queue for manual investigation.* **Questions?**"

---

Let me know which diagram tool you prefer, and I can create the **actual visual** for you! 🎯

