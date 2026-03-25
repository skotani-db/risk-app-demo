# Risk System Databricks Demo

**Version**: 0.5-demo
**Purpose**: Migration pitch demo showcasing Databricks HTAP & Lakehouse advantages

## Architecture Overview

```
[Demo Simulator] → Lakebase (HTAP) → Lakehouse Sync CDC → Delta Lake → Lakeflow Pipeline → Gold Layer
                                                                                                ↓
[Risk Portal (React + FastAPI)] ← Lakebase app_read schema ←─────────────────── JDBC Writeback
```

## Key Demo Points

| # | Feature | Technology | Business Value |
|---|---------|------------|----------------|
| 1 | Real-time HTAP | Lakebase | Trade→Screen in seconds (vs hours with traditional DWH) |
| 2 | Zero-ETL CDC | Lakehouse Sync | No ETL code needed (vs hundreds of lines) |
| 3 | Auto-Lineage | Unity Catalog | Compliance-ready out of the box |
| 4 | Time Travel | Delta Lake | "Show me yesterday 5PM" in one SQL line |
| 5 | Row-Level Security | UC Row Filter | Desk isolation without app code |
| 6 | NL→SQL | Genie | "Which desk has high VaR?" → instant chart |

## Tech Stack

**Frontend**: React 18 + Material UI + TypeScript
**Backend**: FastAPI + Python
**Database**: Lakebase (PostgreSQL-compatible HTAP)
**Data Lake**: Delta Lake + Unity Catalog
**Pipelines**: Lakeflow (DLT)
**Deployment**: Databricks Apps

## Setup & Deployment

See full setup instructions in `docs/SETUP.md`

Quick start:
```bash
# 1. Deploy to Databricks
databricks bundle deploy

# 2. Access app
https://e2-demo-field-eng.cloud.databricks.com/apps/risk-portal
```

---

**Status**: ✅ Ready for deployment
**Last Updated**: 2026-03-25
