#!/usr/bin/env python3
"""
AWS Financial Transaction Data Platform - Interview PowerPoint Generator
Generates a professional 5-slide presentation for technical interview
"""

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor

def create_presentation():
    """Create 5-slide PowerPoint presentation"""
    
    prs = Presentation()
    prs.slide_width = Inches(10)
    prs.slide_height = Inches(7.5)
    
    # Define colors
    AWS_ORANGE = RGBColor(255, 153, 0)
    AWS_BLUE = RGBColor(35, 47, 62)
    WHITE = RGBColor(255, 255, 255)
    LIGHT_GRAY = RGBColor(240, 240, 240)
    DARK_GRAY = RGBColor(80, 80, 80)
    
    # ==================== SLIDE 1: EXECUTIVE SUMMARY ====================
    slide1 = prs.slides.add_slide(prs.slide_layouts[6])  # Blank layout
    background = slide1.background
    fill = background.fill
    fill.solid()
    fill.fore_color.rgb = AWS_BLUE
    
    # Title
    title_box = slide1.shapes.add_textbox(Inches(0.5), Inches(0.5), Inches(9), Inches(1))
    title_frame = title_box.text_frame
    title_frame.text = "AWS Financial Transaction Data Platform"
    title_frame.paragraphs[0].font.size = Pt(44)
    title_frame.paragraphs[0].font.bold = True
    title_frame.paragraphs[0].font.color.rgb = WHITE
    
    # Subtitle
    subtitle_box = slide1.shapes.add_textbox(Inches(0.5), Inches(1.5), Inches(9), Inches(0.5))
    subtitle_frame = subtitle_box.text_frame
    subtitle_frame.text = "Multi-Modal Ingestion | Real-Time & Batch | Serverless Architecture"
    subtitle_frame.paragraphs[0].font.size = Pt(18)
    subtitle_frame.paragraphs[0].font.color.rgb = AWS_ORANGE
    
    # Key metrics (4 columns)
    metrics = [
        ("Data Volume", "3-5M tx/day\n40% Streaming\n60% Batch"),
        ("Latency", "5-15 min\n(Payments)\n1 hour\n(Analytics)"),
        ("Availability", "99.9% SLA"),
        ("Compliance", "PCI-DSS\nGDPR Ready\n7-year Retain")
    ]
    
    y_pos = 2.3
    for i, (label, value) in enumerate(metrics):
        x_pos = 0.5 + (i * 2.2)
        
        # Metric box
        box = slide1.shapes.add_shape(1, Inches(x_pos), Inches(y_pos), Inches(2), Inches(2))
        box.fill.solid()
        box.fill.fore_color.rgb = LIGHT_GRAY
        box.line.color.rgb = AWS_ORANGE
        box.line.width = Pt(2)
        
        # Label
        label_box = slide1.shapes.add_textbox(Inches(x_pos + 0.1), Inches(y_pos + 0.2), Inches(1.8), Inches(0.4))
        label_frame = label_box.text_frame
        label_frame.text = label
        label_frame.paragraphs[0].font.size = Pt(12)
        label_frame.paragraphs[0].font.bold = True
        label_frame.paragraphs[0].font.color.rgb = AWS_BLUE
        
        # Value
        value_box = slide1.shapes.add_textbox(Inches(x_pos + 0.1), Inches(y_pos + 0.7), Inches(1.8), Inches(1.2))
        value_frame = value_box.text_frame
        value_frame.word_wrap = True
        value_frame.text = value
        value_frame.paragraphs[0].font.size = Pt(11)
        value_frame.paragraphs[0].font.color.rgb = DARK_GRAY
    
    # Architecture overview text
    overview_box = slide1.shapes.add_textbox(Inches(0.5), Inches(4.8), Inches(9), Inches(2.5))
    overview_frame = overview_box.text_frame
    overview_frame.word_wrap = True
    
    overview_text = """Core Architecture Flow:
Sources (Streaming + Batch) → AWS Firehose/Lambda/DMS → Bronze Layer (Raw S3, 7-year retention)
→ Glue Jobs (Dedup, Validation, Enrichment) → Silver Layer (Standardized Parquet)
→ Glue Aggregation → Gold Layer (Analytics Dataset + Payments Dataset)
→ Consumption (Athena + QuickSight | Payment System | DynamoDB)

✓ Fully Serverless  ✓ Auto-scaling (1-10M tx/day)  ✓ PCI-DSS Compliant  ✓ <$10K/month cost"""
    
    overview_frame.text = overview_text
    overview_frame.paragraphs[0].font.size = Pt(11)
    overview_frame.paragraphs[0].font.color.rgb = WHITE
    
    # ==================== SLIDE 2: ARCHITECTURE DIAGRAM ====================
    slide2 = prs.slides.add_slide(prs.slide_layouts[6])
    background = slide2.background
    fill = background.fill
    fill.solid()
    fill.fore_color.rgb = WHITE
    
    # Title
    title_box2 = slide2.shapes.add_textbox(Inches(0.5), Inches(0.3), Inches(9), Inches(0.6))
    title_frame2 = title_box2.text_frame
    title_frame2.text = "End-to-End Architecture Diagram"
    title_frame2.paragraphs[0].font.size = Pt(32)
    title_frame2.paragraphs[0].font.bold = True
    title_frame2.paragraphs[0].font.color.rgb = AWS_BLUE
    
    # Architecture diagram in ASCII (simplified for text-based rendering)
    diagram_box = slide2.shapes.add_textbox(Inches(0.5), Inches(1.2), Inches(9), Inches(5.8))
    diagram_frame = diagram_box.text_frame
    diagram_frame.word_wrap = True
    
    diagram_text = """SOURCES                    INGESTION                   DATA LAKE LAYERS                PROCESSING              CONSUMPTION
─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────

Payment Gateway    ┐                         BRONZE (Raw)              Step Functions
  (Webhook)       │                    S3 Parquet (7yr)              Orchestration
                  │ AWS Firehose            • source/dt/hour                    ↓
Compliance Feed   │ Lambda Transform        • Immutable          Glue Jobs: Dedup
  (Push)          │                         • ~600GB/day           Standardize
                  │                                                 Validate
Bank API    ┐     │ AWS Lambda              SILVER (Standard)
 (Pull)     │     │ API Fetcher                                     ↓
            ├──→  └─ EventBridge Cron   S3 Parquet                           
Legacy DB   │        AWS DMS/Glue           • source/dt/tx_type/  Glue Jobs:
 (CDC)      │        Batch Sync            status                 Aggregations
            │                               • Dedup & Validate     Anonymize
SFTP        │                               • PII Masked           Enrich
 (Daily)    │                               • ~4.3TB/day               ↓
            │
            └─────────────────────        GOLD (Curated)       ANALYTICS
                                      S3 Parquet (2yr)         Amazon Athena
                                      
                                      Analytics Layer:        QuickSight
                                      • Anonymized            Dashboards
                                      • Aggregated            (50-200 users)
                                      • Partitioned
                                      
                                      Payments Layer:         Payment System
                                      • DynamoDB              Execution Engine
                                      • SQS Queue
                                      • <5 min freshness

CROSS-CUTTING: AWS Lake Formation (Governance) | AWS IAM (Access Control) | AWS Secrets Mgr (Credentials)
              CloudTrail (Audit) | CloudWatch (Monitoring) | AWS KMS (Encryption) | Glue Catalog (Lineage)"""
    
    diagram_frame.text = diagram_text
    diagram_frame.paragraphs[0].font.size = Pt(8.5)
    diagram_frame.paragraphs[0].font.name = 'Courier New'
    diagram_frame.paragraphs[0].font.color.rgb = AWS_BLUE
    for paragraph in diagram_frame.paragraphs:
        paragraph.font.size = Pt(8.5)
        paragraph.font.name = 'Courier New'
    
    # ==================== SLIDE 3: INGESTION & PROCESSING ====================
    slide3 = prs.slides.add_slide(prs.slide_layouts[6])
    background = slide3.background
    fill = background.fill
    fill.solid()
    fill.fore_color.rgb = WHITE
    
    # Title
    title_box3 = slide3.shapes.add_textbox(Inches(0.5), Inches(0.3), Inches(9), Inches(0.6))
    title_frame3 = title_box3.text_frame
    title_frame3.text = "Ingestion Patterns & Transformation Strategy"
    title_frame3.paragraphs[0].font.size = Pt(32)
    title_frame3.paragraphs[0].font.bold = True
    title_frame3.paragraphs[0].font.color.rgb = AWS_BLUE
    
    # Three columns: Streaming, Batch, Historical
    columns = [
        {
            "title": "STREAMING (40% volume)",
            "x": 0.5,
            "content": """Sources:
• Payment Gateway (Webhook)
• Compliance Feed (Queue)

Flow:
Webhook → Firehose → Lambda
→ S3 Bronze → Kinesis Stream

Latency: 1-2 minutes
Freshness: Real-time
Consumers: Payment processor

Tech Stack:
• AWS Firehose
• Lambda (100ms)
• Kinesis (24-hr buffer)
• Cost: $0.04/M records"""
        },
        {
            "title": "BATCH (60% volume)",
            "x": 3.5,
            "content": """Sources:
• Bank API (Every 15 min)
• Legacy DB (CDC, hourly)
• SFTP Partner (Daily)

Flow:
EventBridge Cron → Lambda/DMS
→ S3 Bronze → Step Functions
→ Glue Jobs (Dedup+Std)
→ S3 Silver

Latency: 15-45 minutes
SLA: Met (45 min max)

Tech Stack:
• EventBridge (Scheduler)
• Lambda/DMS (Extraction)
• Step Functions (Orch)
• Glue Jobs (10 DPU)
• Cost: $200-300/month"""
        },
        {
            "title": "HISTORICAL (Quarterly)",
            "x": 6.5,
            "content": """Source:
• Archive (50M records/QTR)
• Bulk Parquet/CSV upload

Flow:
S3 Staging → Glue Parallel
Load (100 DPU) → 10-15 min
→ Dedup → Standardize
→ S3 Silver

Volume: 75GB per load
Frequency: Quarterly
Duration: 10-15 minutes

Tech Stack:
• AWS Glue (High DPU)
• Parallel load (500+ tasks)
• Data reconciliation
• Cost: ~$50 per load"""
        }
    ]
    
    for col in columns:
        # Title box
        title_bg = slide3.shapes.add_shape(1, Inches(col["x"]), Inches(1.1), Inches(2.8), Inches(0.4))
        title_bg.fill.solid()
        title_bg.fill.fore_color.rgb = AWS_ORANGE
        title_bg.line.color.rgb = AWS_BLUE
        
        title_text_box = slide3.shapes.add_textbox(Inches(col["x"] + 0.1), Inches(1.15), Inches(2.6), Inches(0.3))
        title_text_frame = title_text_box.text_frame
        title_text_frame.text = col["title"]
        title_text_frame.paragraphs[0].font.size = Pt(11)
        title_text_frame.paragraphs[0].font.bold = True
        title_text_frame.paragraphs[0].font.color.rgb = WHITE
        
        # Content box
        content_bg = slide3.shapes.add_shape(1, Inches(col["x"]), Inches(1.6), Inches(2.8), Inches(5.5))
        content_bg.fill.solid()
        content_bg.fill.fore_color.rgb = LIGHT_GRAY
        content_bg.line.color.rgb = AWS_ORANGE
        content_bg.line.width = Pt(1)
        
        # Content text
        content_box = slide3.shapes.add_textbox(Inches(col["x"] + 0.15), Inches(1.75), Inches(2.5), Inches(5.2))
        content_frame = content_box.text_frame
        content_frame.word_wrap = True
        content_frame.text = col["content"]
        content_frame.paragraphs[0].font.size = Pt(9)
        content_frame.paragraphs[0].font.color.rgb = AWS_BLUE
        for paragraph in content_frame.paragraphs:
            paragraph.font.size = Pt(9)
            paragraph.space_before = Pt(2)
            paragraph.space_after = Pt(2)
    
    # Transformation strategy at bottom
    strategy_box = slide3.shapes.add_textbox(Inches(0.5), Inches(7.2), Inches(9), Inches(0.3))
    strategy_frame = strategy_box.text_frame
    strategy_frame.text = "Transformation Strategy: ELT (Extract-Load-Transform) | Load raw first (immutable) → Transform in-place on S3 → Re-run transforms easily → Full audit trail"
    strategy_frame.paragraphs[0].font.size = Pt(9)
    strategy_frame.paragraphs[0].font.italic = True
    strategy_frame.paragraphs[0].font.color.rgb = DARK_GRAY
    
    # ==================== SLIDE 4: SECURITY, GOVERNANCE & QUALITY ====================
    slide4 = prs.slides.add_slide(prs.slide_layouts[6])
    background = slide4.background
    fill = background.fill
    fill.solid()
    fill.fore_color.rgb = WHITE
    
    # Title
    title_box4 = slide4.shapes.add_textbox(Inches(0.5), Inches(0.3), Inches(9), Inches(0.6))
    title_frame4 = title_box4.text_frame
    title_frame4.text = "Security, Governance & Data Quality"
    title_frame4.paragraphs[0].font.size = Pt(32)
    title_frame4.paragraphs[0].font.bold = True
    title_frame4.paragraphs[0].font.color.rgb = AWS_BLUE
    
    # Three columns: Security, Governance, Quality
    sec_gov_quality = [
        {
            "title": "🔒 SECURITY",
            "x": 0.5,
            "items": [
                "Access Control:",
                "• IAM (coarse-grained)",
                "• Lake Formation (row/col)",
                "",
                "Encryption:",
                "• At rest: SSE-S3/KMS",
                "• In transit: TLS 1.2+",
                "",
                "Credentials:",
                "• Secrets Manager",
                "• Auto-rotation (30d)",
                "",
                "Audit:",
                "• CloudTrail (all API calls)",
                "• VPC endpoints (private)"
            ]
        },
        {
            "title": "📊 GOVERNANCE & LINEAGE",
            "x": 3.5,
            "items": [
                "Glue Data Catalog:",
                "• Database: financial_lake",
                "• Tables: raw/standardized/gold",
                "• Column-level lineage",
                "",
                "AWS DataZone:",
                "• Self-service discovery",
                "• Asset publishing",
                "• Data sharing workflows",
                "",
                "Lineage Tracking:",
                "• Source → Transform → Output",
                "• Job metadata (who/when/why)",
                "• Schema versioning (v1.0, v2.0)"
            ]
        },
        {
            "title": "✓ DATA QUALITY",
            "x": 6.5,
            "items": [
                "Validation Checks:",
                "• Schema compliance",
                "• Type validation (numeric)",
                "• Null checks",
                "• Range validation (0.01-10M)",
                "• Referential integrity",
                "• Freshness (timestamp ≤ now)",
                "",
                "On Failure:",
                "• Quarantine to DLQ",
                "• SNS alert to team",
                "• Manual review + reprocess",
                "",
                "Monitoring:",
                "• Quality score: 99%+ target",
                "• SLA compliance dashboard",
                "• Alert on <95% score"
            ]
        }
    ]
    
    for item in sec_gov_quality:
        # Title box
        title_bg = slide4.shapes.add_shape(1, Inches(item["x"]), Inches(1.1), Inches(2.8), Inches(0.35))
        title_bg.fill.solid()
        title_bg.fill.fore_color.rgb = AWS_ORANGE
        title_bg.line.color.rgb = AWS_BLUE
        
        title_text_box = slide4.shapes.add_textbox(Inches(item["x"] + 0.1), Inches(1.15), Inches(2.6), Inches(0.25))
        title_text_frame = title_text_box.text_frame
        title_text_frame.text = item["title"]
        title_text_frame.paragraphs[0].font.size = Pt(10)
        title_text_frame.paragraphs[0].font.bold = True
        title_text_frame.paragraphs[0].font.color.rgb = WHITE
        
        # Content box
        content_bg = slide4.shapes.add_shape(1, Inches(item["x"]), Inches(1.55), Inches(2.8), Inches(5.75))
        content_bg.fill.solid()
        content_bg.fill.fore_color.rgb = LIGHT_GRAY
        content_bg.line.color.rgb = AWS_ORANGE
        content_bg.line.width = Pt(1)
        
        # Content text
        content_text = "\n".join(item["items"])
        content_box = slide4.shapes.add_textbox(Inches(item["x"] + 0.15), Inches(1.7), Inches(2.5), Inches(5.5))
        content_frame = content_box.text_frame
        content_frame.word_wrap = True
        content_frame.text = content_text
        content_frame.paragraphs[0].font.size = Pt(8.5)
        content_frame.paragraphs[0].font.color.rgb = AWS_BLUE
        for paragraph in content_frame.paragraphs:
            paragraph.font.size = Pt(8.5)
            paragraph.space_before = Pt(1)
            paragraph.space_after = Pt(1)
    
    # ==================== SLIDE 5: DESIGN DECISIONS & Q&A ====================
    slide5 = prs.slides.add_slide(prs.slide_layouts[6])
    background = slide5.background
    fill = background.fill
    fill.solid()
    fill.fore_color.rgb = WHITE
    
    # Title
    title_box5 = slide5.shapes.add_textbox(Inches(0.5), Inches(0.3), Inches(9), Inches(0.6))
    title_frame5 = title_box5.text_frame
    title_frame5.text = "Key Design Decisions & Interview Q&A"
    title_frame5.paragraphs[0].font.size = Pt(32)
    title_frame5.paragraphs[0].font.bold = True
    title_frame5.paragraphs[0].font.color.rgb = AWS_BLUE
    
    # Q&A content
    qa_content = """Q1: Why Firehose over Kinesis?
A: Fully managed, auto-batches to S3, built-in Lambda transform, $0.04/M records vs Kinesis $0.36/shard-hr. Trade-off: 1+ min buffer latency.

Q2: Why Glue ETL vs Lambda?
A: Glue is PySpark (50x faster, distributed), auto-scales (2-100 DPU), native Glue Catalog. Lambda: <100KB, <5min only.

Q3: Why ELT not ETL?
A: Load raw first (immutable audit trail), transform on S3 (cheaper), replay easily. Raw data always available for compliance.

Q4: Why Step Functions vs Airflow?
A: Serverless (no infra), native AWS, $25/M state transitions. Airflow better for multi-cloud, complex scheduling.

Q5: Why Parquet + Snappy not CSV + GZIP?
A: Parquet columnar (predicate pushdown), Snappy 35% ratio (fast), 90% query cost reduction. Athena loves Parquet.

Q6: Why S3 lake vs Redshift warehouse?
A: Cost ($0.023/GB vs $1K+/month), flexibility (schema-on-read), scale (Athena 100+ concurrent). Redshift: sub-sec OLAP, complex joins.

Q7: Why DynamoDB for payments (not RDS)?
A: <10ms latency, auto-scale, on-demand cost, 3-AZ durability, TTL for cleanup. RDS: 50-100ms, manual scaling.

Q8: How handle PII (PCI-DSS)?
A: Detect→Mask→Anonymize→Encrypt→Access Control→Audit. Lake Formation row/col-level, CloudTrail logs, KMS encryption.

Q9: Data quality failures?
A: Quarantine→S3 DLQ→SNS Alert→Email owner→Manual fix→Reprocess. 95%+ pass first time (rest quarantined).

Q10: Idempotency & duplicates?
A: Source cursor + Window function dedup + DynamoDB lookup + Batch reconciliation. Reprocessing = same result (safe to retry)."""
    
    qa_box = slide5.shapes.add_textbox(Inches(0.5), Inches(1.1), Inches(9), Inches(6))
    qa_frame = qa_box.text_frame
    qa_frame.word_wrap = True
    qa_frame.text = qa_content
    qa_frame.paragraphs[0].font.size = Pt(9)
    qa_frame.paragraphs[0].font.color.rgb = AWS_BLUE
    
    for paragraph in qa_frame.paragraphs:
        paragraph.font.size = Pt(9)
        if paragraph.text.startswith("Q"):
            paragraph.font.bold = True
            paragraph.font.color.rgb = AWS_ORANGE
        else:
            paragraph.font.color.rgb = DARK_GRAY
        paragraph.space_before = Pt(2)
        paragraph.space_after = Pt(2)
    
    # Footer
    footer_box = slide5.shapes.add_textbox(Inches(0.5), Inches(7.2), Inches(9), Inches(0.3))
    footer_frame = footer_box.text_frame
    footer_frame.text = "💡 Closing: Serverless architecture scales 3-5M tx/day. PCI-DSS compliant with multi-layer PII protection. 60% cheaper than Redshift. Audit trail via CloudTrail. 99.9% availability."
    footer_frame.paragraphs[0].font.size = Pt(9)
    footer_frame.paragraphs[0].font.italic = True
    footer_frame.paragraphs[0].font.color.rgb = AWS_BLUE
    
    # Save presentation
    output_path = "AWS_Financial_Data_Architecture_Interview.pptx"
    prs.save(output_path)
    print(f"✅ PowerPoint created: {output_path}")
    print(f"📊 Total slides: 5")
    print(f"📈 Slide breakdown:")
    print(f"   1. Executive Summary & Key Metrics")
    print(f"   2. End-to-End Architecture Diagram")
    print(f"   3. Ingestion Patterns & Processing Strategy")
    print(f"   4. Security, Governance & Data Quality")
    print(f"   5. Design Decisions & Interview Q&A")
    
if __name__ == "__main__":
    create_presentation()
