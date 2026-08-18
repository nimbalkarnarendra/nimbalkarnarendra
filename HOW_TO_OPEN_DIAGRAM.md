# 📊 HOW TO OPEN & USE THE DRAW.IO ARCHITECTURE DIAGRAM

## **Quick Start (3 Steps)**

### **Option 1: Online (No Installation - Recommended)**

**STEP 1:** Go to Draw.io
```
https://app.diagrams.net
```

**STEP 2:** Open the XML file
- Click: **File → Open from → GitHub** (or URL)
- Or: **File → Open** → Select the XML file from your computer
- URL: Copy-paste the raw GitHub link:
  ```
  https://raw.githubusercontent.com/nimbalkarnarendra/nimbalkarnarendra/main/AWS_Financial_Architecture_DrawIO.xml
  ```

**STEP 3:** View the diagram
- It loads automatically with all colors, shapes, and connections
- You can edit, zoom, print, or export

✅ **Done! Ready to present**

---

### **Option 2: Download & Open Locally**

**STEP 1:** Download the file
```bash
# From GitHub (click "Download" on the XML file)
# Or use curl:
curl -o AWS_Financial_Architecture_DrawIO.xml \
  https://raw.githubusercontent.com/nimbalkarnarendra/nimbalkarnarendra/main/AWS_Financial_Architecture_DrawIO.xml
```

**STEP 2:** Open with Draw.io
- Go to: https://app.diagrams.net
- Click: **File → Open** → Select the downloaded XML file
- (Or drag-drop the file into Draw.io)

**STEP 3:** View & Edit
- Fully interactive in the browser
- Can add/remove/modify components
- Save changes locally or to GitHub

---

### **Option 3: Open in Desktop App**

**Install Draw.io Desktop:**
```bash
# macOS
brew install draw.io

# Windows - Download from:
https://github.com/jgraph/drawio-desktop/releases

# Linux
snap install drawio
```

**Then open the file:**
```bash
# On macOS/Linux
open AWS_Financial_Architecture_DrawIO.xml

# On Windows - Right-click → Open with → Draw.io
```

---

## **WHAT YOU'LL SEE**

```
┌─────────────────────────────────────────────────────────────────┐
│  AWS Financial Transaction Data Platform Architecture          │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  SOURCES (Top)                                                  │
│  ├─ Payment Gateway (Webhook)                                  │
│  ├─ Compliance Feed (Queue)                                    │
│  ├─ Bank API (Pull)                                            │
│  ├─ Legacy DB (CDC)                                            │
│  ├─ SFTP Partner (Daily)                                       │
│  └─ Archive (Quarterly)                                        │
│                           ↓                                     │
│  API GATEWAY (Secure Entry Point)                              │
│  ├─ /transactions/stream (Streaming)                           │
│  ├─ /transactions/batch (Batch)                                │
│  ├─ /validate-webhook (Signature verify)                       │
│  ├─ Presigned URLs (Archive uploads)                           │
│  └─ WAF + Rate Limiting + TLS 1.2+                             │
│                           ↓                                     │
│  INGESTION LAYER                                                │
│  ├─ AWS Firehose (1-2 min buffer)                              │
│  ├─ AWS Lambda (API fetch)                                     │
│  ├─ AWS DMS (CDC replication)                                  │
│  ├─ AWS Glue (Parallel historical load)                        │
│  └─ EventBridge (Orchestration triggers)                       │
│                           ↓                                     │
│  S3 BRONZE (Raw, Immutable, 7-year)                            │
│                           ↓                                     │
│  PROCESSING (Step Functions Orchestrated)                       │
│  ├─ Glue Dedup (Window function)                               │
│  ├─ Glue Standardization (Type casting + PII mask)             │
│  ├─ Glue Enrichment (Customer join)                            │
│  └─ Quality Checks (Schema validation)                         │
│                        ↙     ↘                                  │
│                   PASS      FAIL                                │
│                     │          │                                │
│                     ↓          ↓                                │
│  S3 SILVER     DLQ + SNS Alert                                 │
│  (Standardized) Manual Review                                  │
│         │                                                       │
│      ┌──┴──┐                                                    │
│      │     │                                                    │
│      ↓     ↓                                                    │
│   GOLD  GOLD                                                    │
│   Analytics Payments                                           │
│   (Curated) (Real-time)                                        │
│      │     │                                                    │
│      ├─────┤                                                    │
│      │ │ │ │                                                    │
│      ↓ ↓ ↓ ↓                                                    │
│   Athena QuickSight DynamoDB SQS → Payment Exec                │
│   (SQL)   (BI)      (<10ms)   (Queue)                          │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## **FEATURES OF THE DIAGRAM**

✅ **Color-Coded Layers:**
- 🟠 Orange: API Gateway (security entry)
- 🔵 Blue: AWS services (Firehose, Lambda, etc.)
- 🟡 Yellow: Data storage (S3 layers)
- 🟣 Purple: Processing (Glue jobs)
- 🟢 Green: Analytics (Athena, QuickSight)

✅ **Connected Flow:**
- All arrows show data flow direction
- Parallel processing paths (streaming + batch)
- Error handling path (DLQ)

✅ **Cross-Cutting Components:**
- Security (IAM, Lake Formation, KMS)
- Governance (Glue Catalog, DataZone)
- Monitoring (CloudWatch, CloudTrail)
- Compliance (PCI-DSS, GDPR)

✅ **Interactive Elements:**
- Click any component to see details
- Edit text, colors, positions
- Add notes or comments
- Print-ready layout

---

## **HOW TO PRESENT IN INTERVIEW**

### **Setup (5 minutes before)**
```
1. Open https://app.diagrams.net
2. Load the AWS_Financial_Architecture_DrawIO.xml file
3. Zoom to fit: View → Fit
4. Fullscreen mode: Press F11 (or Ctrl+Shift+F)
5. Test screen sharing with your video conferencing tool
```

### **During Presentation**
```
Start from top (Sources) and walk down:

1. SOURCES (30 sec)
   "We ingest from 6+ sources: streaming webhooks, batch APIs, 
    CDC from databases, and quarterly archives."

2. API GATEWAY (45 sec) ⭐ KEY POINT
   "Every request goes through API Gateway for secure entry.
    We validate API keys, verify HMAC signatures, rate-limit 
    to 10K requests/sec, and log everything to CloudTrail.
    This protects against unauthorized access and DDoS attacks."

3. INGESTION (30 sec)
   "Streaming: Firehose buffers to S3 in 1-2 minutes.
    Batch: Lambda and DMS fetch every 15 min to hourly.
    Historical: Glue parallel load for 50M records in 15 min."

4. DATA LAKE (45 sec)
   "Bronze layer: Immutable raw data (7 years retention).
    Silver layer: Standardized, deduplicated, PII masked.
    Gold layer: Two paths - analytics (anonymized) and 
    payments (real-time DynamoDB)."

5. PROCESSING (1 min) ⭐ KEY POINT
   "Step Functions orchestrates: Dedup → Standardize → Enrich.
    Glue jobs handle distributed processing (50x parallelism).
    Quality checks validate 99% pass rate.
    Failed records go to DLQ for manual review."

6. CONSUMPTION (30 sec)
   "Analytics: Athena SQL queries on Gold analytics layer.
    QuickSight dashboards for 50-200 business users.
    Payments: Real-time DynamoDB + SQS for execution."

7. CROSS-CUTTING (1 min) ⭐ KEY POINT
   "Security: Multi-layer protection (IAM, Lake Formation, KMS).
    Governance: Lineage tracking via Glue Catalog.
    Monitoring: CloudWatch metrics, CloudTrail audit logs.
    Compliance: PCI-DSS compliant, GDPR ready."

Total Walkthrough: ~5 minutes
Allows 2-3 minutes for questions per component
```

### **Print for Interviews**
- **Option 1:** Print as PDF (File → Export → PDF)
- **Option 2:** Print directly (File → Print → fit to 1 page)
- **Option 3:** Take screenshot (Cmd+Shift+4 on Mac / Win+Shift+S on Windows)

---

## **CUSTOMIZATION (If Needed)**

### **Edit in Draw.io:**
1. Double-click any component to edit text
2. Right-click → Format to change colors
3. Drag components to reposition
4. Add text boxes with Insert → Text
5. Save locally: File → Save As

### **Add Your Company Logo:**
1. Insert → Image → Upload logo
2. Position in top-right corner
3. Size: 100x100px

### **Change Title:**
1. Double-click the title
2. Replace with your company/project name
3. Save

---

## **TROUBLESHOOTING**

### **Q: File won't open**
**A:** Make sure you're using:
- ✅ Raw GitHub URL (https://raw.githubusercontent.com/...)
- ✅ Not the regular GitHub URL (github.com/...)
- ✅ Drawing.io (not draw.io with typo)

### **Q: Diagram looks small/zoomed**
**A:** Use View menu:
- Click View → Fit (auto-zoom to fit screen)
- Or Ctrl+Shift+F (fullscreen)
- Or use scroll wheel to zoom

### **Q: Can't edit components**
**A:** 
- Make sure you're logged in to Draw.io
- Click to select component first, then double-click to edit
- Or right-click → Edit

### **Q: Want to share with team**
**A:**
- File → Export → PNG/PDF (for email)
- File → Publish (get shareable link)
- Or push to GitHub and share the raw XML link

---

## **INTERVIEW PRO TIPS**

### **During Screen Sharing:**
1. **Hide taskbar** (F11 fullscreen)
2. **Zoom in on sections** (Ctrl++ to enlarge)
3. **Point and click** to highlight components
4. **Use presenter notes** (keep our Q&A guide handy)
5. **Have 30-second pause** between sections for questions

### **Expected Questions & Answers:**

**Q: Why API Gateway instead of direct Lambda?**
A: "API Gateway provides centralized security—TLS 1.2+ enforcement, 
API key validation, rate limiting, WAF protection, and CloudTrail 
logging. All requests are audited. Direct Lambda would lack these 
enterprise controls."

**Q: How do you prevent duplicate transactions?**
A: "Three layers: First, source cursor (only fetch new since last run). 
Second, Glue window function dedup on transaction ID. Third, DynamoDB 
lookup before payment execution. Reprocessing is idempotent—same 
input always produces same output."

**Q: What if a batch job fails?**
A: "Step Functions retries 2x automatically. If it fails, the failed 
records go to S3 dead-letter queue. We alert via SNS, owner reviews 
the root cause, fixes either the source data or transformation logic, 
then reruns. CloudTrail audits every step."

**Q: How do you maintain 99.9% availability?**
A: "Serverless architecture means no infrastructure to manage. 
S3 is 99.99% durable across 3 AZs. Glue jobs auto-scale. Lambda 
concurrent executions are unlimited. DynamoDB auto-scales. No 
single points of failure."

**Q: Cost compared to Redshift?**
A: "Redshift: $1K+/month minimum (even if unused).
Our stack: ~$3.6-5.3K/month for 3-5M tx/day. 
We save 60% with serverless pay-per-use model.
Plus flexibility: add new sources without schema changes."

---

## **FILE LOCATIONS**

All files are in your GitHub repo:

```
nimbalkarnarendra/nimbalkarnarendra/

├── AWS_Financial_Architecture_DrawIO.xml  ← THIS FILE (diagram)
├── ARCHITECTURE_WITH_API_GATEWAY.md       ← Detailed specs
├── generate_pptx.py                       ← PowerPoint generator
├── README.md                              ← Overview
└── (other documentation)
```

**View on GitHub:**
```
https://github.com/nimbalkarnarendra/nimbalkarnarendra/blob/main/AWS_Financial_Architecture_DrawIO.xml
```

**Raw XML URL (for Draw.io):**
```
https://raw.githubusercontent.com/nimbalkarnarendra/nimbalkarnarendra/main/AWS_Financial_Architecture_DrawIO.xml
```

---

## **NEXT STEPS FOR YOUR INTERVIEW**

1. ✅ **Test the diagram** (open in Draw.io right now)
2. ✅ **Review the 5-minute walkthrough** above
3. ✅ **Read ARCHITECTURE_WITH_API_GATEWAY.md** (detailed specs)
4. ✅ **Practice explaining each layer** (30 seconds each)
5. ✅ **Print or screenshot** for reference during interview
6. ✅ **Have talking points ready** (use Q&A section above)
7. ✅ **Do a screen share test** with a friend

---

## **QUICK REFERENCE: KEY NUMBERS TO MEMORIZE**

Before your interview, memorize these:

- **Data Volume:** 3-5M transactions/day
- **Streaming:** 40% (600GB/day via Firehose)
- **Batch:** 60% (4.3TB/day via Lambda/DMS)
- **Latency:** 5-15 min (payments), 1 hour (analytics)
- **Availability:** 99.9% SLA
- **Retention:** 7 years (raw), 2 years (analytics)
- **Cost:** $3.6-5.3K/month (60% cheaper than Redshift)
- **DynamoDB:** <10ms reads (payment execution)
- **Athena:** $0.005/GB scanned (Parquet optimized)
- **Quality:** 99%+ records pass validation
- **Compliance:** PCI-DSS Level 3, GDPR ready

---

## **FINAL CHECKLIST**

Before your interview:

- [ ] Downloaded AWS_Financial_Architecture_DrawIO.xml
- [ ] Opened in Draw.io online
- [ ] Zoomed to fit screen
- [ ] Tested fullscreen mode
- [ ] Did a screen share test
- [ ] Read ARCHITECTURE_WITH_API_GATEWAY.md
- [ ] Reviewed 5-minute walkthrough above
- [ ] Practiced explaining each layer
- [ ] Memorized key metrics
- [ ] Prepared answers to Q&A
- [ ] Printed backup (PDF or screenshot)
- [ ] Tested internet connection
- [ ] Charged laptop battery

**You're ready! 🚀**

---

**Any questions?** Just open the XML file and start exploring. The diagram is fully interactive and self-explanatory!
