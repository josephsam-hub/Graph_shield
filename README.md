# GraphShield — "The Unseen Eye"
### AI-Powered Fund Flow Fraud Detection for Banking & Financial Intelligence

![FastAPI](https://img.shields.io/badge/FastAPI-Python_3.11-009688?style=flat-square&logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-18+-61DAFB?style=flat-square&logo=react&logoColor=black)
![Neo4j](https://img.shields.io/badge/Neo4j-5.15-008CC1?style=flat-square&logo=neo4j&logoColor=white)
![Redis](https://img.shields.io/badge/Redis-Upstash-DC382D?style=flat-square&logo=redis&logoColor=white)
![LangGraph](https://img.shields.io/badge/LangGraph-Agent_Orchestration-FF6B35?style=flat-square)
![Claude](https://img.shields.io/badge/Claude-Sonnet_4.5-8B5CF6?style=flat-square)
![Railway](https://img.shields.io/badge/Backend-Railway-0B0D0E?style=flat-square&logo=railway&logoColor=white)
![Vercel](https://img.shields.io/badge/Frontend-Vercel-000000?style=flat-square&logo=vercel&logoColor=white)

> **iDEA 2.0 Hackathon 2026 — PS3 Submission | Team DOWN_THE_TOWN**
> *"Transaction ingested → graph analysed → fraud ring detected → STR filed. Investigator does nothing."*

---

## Table of Contents

1. [The Problem](#1-the-problem)
2. [Persona — Meet Priya](#2-persona--meet-priya)
3. [Solution — GraphShield](#3-solution--graphshield)
4. [Live Demo](#4-live-demo)
5. [Dashboard Features](#5-dashboard-features)
6. [5 Fraud Detection Algorithms](#6-5-fraud-detection-algorithms)
7. [Risk Scoring Engine](#7-risk-scoring-engine)
8. [AI Explanation Layer](#8-ai-explanation-layer)
9. [LangGraph Agent Orchestration](#9-langgraph-agent-orchestration)
10. [Zero-Touch STR Generation](#10-zero-touch-str-generation)
11. [Fraud Defense & Graph Intelligence](#11-fraud-defense--graph-intelligence)
12. [Tech Stack](#12-tech-stack)
13. [System Architecture](#13-system-architecture)
14. [Repository Structure](#14-repository-structure)

---

## 1. The Problem

India's financial system processes over **₹30,252 crore** in fraudulent transactions annually. Banks are required to file Suspicious Transaction Reports (STRs) with FIU-IND — but the process is entirely manual.

A fraud investigator at a bank today:
- Reviews hundreds of transaction records in spreadsheets
- Manually traces fund flows across multiple accounts
- Writes STR narratives from scratch for each case
- Takes **3–5 days** per case, missing real-time fraud rings

**No automated system in Indian banking connects the dots across accounts, detects circular fund flows in real time, and generates FIU-IND compliant STRs automatically. GraphShield fills this gap.**

---

## 2. Persona — Meet Priya

```
┌─────────────────────────────────────────────────────────┐
│  Name        : Priya Nair                               │
│  Age         : 31                                       │
│  Role        : Fraud Investigator, Union Bank of India  │
│  Location    : Mumbai, Maharashtra                      │
│  Daily Load  : 40–60 alerts to review manually          │
│  Tools Today : Excel + Core Banking System              │
│  Pain Point  : Misses fraud rings that span 4+ accounts │
│  STR Time    : 3–5 days per case, manually written      │
│  Miss Rate   : ~35% of complex layering cases undetected│
└─────────────────────────────────────────────────────────┘
```

### Priya's Day With GraphShield

- At 9:00 AM, a transaction of ₹12L arrives: ACC0001 → ACC0002
- GraphShield ingests it via Kafka → Neo4j graph updated instantly
- Cycle detector fires: ACC0001 → ACC0002 → ACC0003 → ACC0004 → ACC0001 in 68 hours
- LangGraph agent cascades: all 4 ring members scored simultaneously
- Fraud score: 94/100 — ESCALATE flag raised
- Claude AI writes: *"Account ACC0001 completed a ₹47L round-trip through 4 shell accounts in 68 hours — classic layering pattern consistent with hawala operations."*
- **Priya opens her dashboard. STR PDF is already generated. She clicks approve. Done in 4 minutes.**

---

## 3. Solution — GraphShield

GraphShield is an **AI-powered fund flow fraud detection platform** for banking fraud investigators.

### Core Principles

- **Graph-native** — Fraud rings are graph problems. Neo4j finds what spreadsheets cannot.
- **Parametric detection** — 5 objective, threshold-based detectors. No black-box ML guessing.
- **Concurrent** — All 5 detectors run in parallel via ThreadPoolExecutor. Total time = slowest detector, not sum.
- **Cascading** — LangGraph agent auto-scores every account in a detected fraud ring.
- **Zero-touch STR** — Trigger fires → fraud check → AI narrative → PDF generated. Investigator reviews, not writes.
- **Explainable** — Every alert includes plain English evidence. Claude writes the STR narrative.

---

## 4. Live Demo

| Component | URL |
|-----------|-----|
| Frontend Dashboard | https://graphshield.vercel.app |
| Backend API | https://graphshield-backend.up.railway.app |
| API Docs | https://graphshield-backend.up.railway.app/docs |
| Neo4j Browser | http://localhost:7474 (local) |

**Demo accounts (pre-loaded fraud scenarios):**

| Account | Risk Score | Alert Level | Primary Pattern |
|---------|-----------|-------------|-----------------|
| ACC0001 | 94.0 | HIGH | Round-trip fraud ring (4 accounts, ₹47L) |
| ACC0002 | 87.0 | HIGH | Structuring (18 transfers under ₹50K in 24hrs) |
| ACC0003 | 91.0 | HIGH | Dormant activation + mule network |
| ACC0004 | 88.0 | HIGH | Rapid layering (funds to 9 accounts in 60 min) |
| ACC0005 | 85.0 | HIGH | Mule network (connected to 4 HIGH-risk accounts) |

### Dev Mode vs Production Mode

| Feature | Dev Mode | Production Mode |
|---------|----------|-----------------|
| Data | Pre-loaded demo scenarios | Live transaction ingestion |
| Detectors | All 5 run on demo data | Kafka-triggered real-time |
| AI Explanation | Requires `ANTHROPIC_API_KEY` | Claude Sonnet 4.5 live |
| Payouts | N/A (detection only) | FIU-IND STR submission |
| Simulate | `POST /ingest` with test data | Kafka consumer auto-triggers |

---

## 5. Dashboard Features

### Alert List (Left Panel)
- All accounts with `risk_score ≥ 70` sorted by score descending
- Risk badge: RED for HIGH, AMBER for MEDIUM, GREEN for LOW
- Risk score progress bar (0–100)
- Redis cache-first: sub-100ms response on repeat loads
- Pull-to-refresh with live rescoring via `/alerts/{id}/rescore`

### Graph View (Centre Panel)
- Cytoscape.js fraud ring visualization with cose-bilkent layout
- Node colour: RED (HIGH >70), AMBER (MEDIUM 40–70), GREY (LOW)
- Node size proportional to total outgoing transfer volume
- Edge thickness proportional to transaction amount
- Animated layout on load (1000ms spring physics)
- Selected account node pulses with CSS keyframe animation
- Subgraph depth configurable (default: 3 hops)

### Node Detail Panel (Right Panel)
- Account ID, risk score, alert level
- Fraud patterns detected with confidence % per detector
- AI explanation card (Claude-generated, plain English)
- Total amount transferred (outgoing)
- Generate STR PDF button — downloads in < 5 seconds
- Rescore button — re-runs all 5 detectors live

---

## 6. Five Fraud Detection Algorithms

### Detector Table

| # | Detector | Neo4j Query Pattern | Threshold | Weight |
|---|----------|--------------------|-----------|----|
| 1 | Cycle Detection | `MATCH path=(a)-[:TRANSFERRED*3..6]->(a)` | Any cycle in 72hrs | 0.40 |
| 2 | Structuring | Count transfers < ₹50K in 24hrs | ≥5 transfers, total > ₹2L | 0.30 |
| 3 | Rapid Layering | Count unique receivers in 60 min | ≥5 unique accounts | 0.15 |
| 4 | Dormant Activation | Account status = 'dormant' + high-value txn | Any transfer > ₹1L | 0.15 |
| 5 | Mule Network | Neighbors with `risk_score > 70` within 2 hops | ≥2 high-risk neighbors | 0.10 |

### Cycle Detection (Weight: 0.40)
Detects round-trip transactions where funds return to the originating account through intermediate accounts.

**Indicators:**
- Circular paths of 3–6 hops
- Time window: 72 hours
- Returns highest-value cycle (ORDER BY total_amount DESC)
- 5-second query timeout with LIMIT 5 for performance

**Confidence formula:** `min(0.95, 0.6 + hops × 0.07)`

### Structuring / Smurfing (Weight: 0.30)
Identifies multiple small transactions deliberately kept below ₹50,000 to avoid reporting thresholds.

**Indicators:**
- ≥5 outgoing transfers under ₹50,000 in 24 hours
- Combined total exceeds ₹2,00,000
- Classic smurfing pattern for hawala and cash conversion

**Confidence formula:** `min(0.90, 0.5 + count × 0.05)`

### Rapid Layering (Weight: 0.15)
Detects rapid dispersion of funds to multiple unique accounts within a short window — the "layering" phase of money laundering.

**Indicators:**
- ≥5 unique recipient accounts within 60 minutes
- High transaction velocity
- Consistent with placement → layering → integration cycle

**Confidence formula:** `min(0.88, 0.5 + receivers × 0.06)`

### Dormant Account Activation (Weight: 0.15)
Flags accounts that were inactive and suddenly execute high-value transfers — a common pattern in account takeover and shell company activation.

**Indicators:**
- Account `status = 'dormant'` in Neo4j
- Any outgoing transfer > ₹1,00,000
- Sudden reactivation without gradual warm-up

**Confidence:** Fixed at 0.82 (high certainty when both conditions met)

### Mule Network Analysis (Weight: 0.10)
Identifies accounts connected to known high-risk accounts within 2 transaction hops — the "guilt by association" signal.

**Indicators:**
- ≥2 neighbors with `risk_score > 70` within 2 hops
- Average neighbor risk score tracked
- Propagates fraud signal through the network

**Confidence formula:** `min(0.85, 0.4 + neighbors × 0.1)`

---

## 7. Risk Scoring Engine

### Composite Score Formula
```
score = Σ [detector.confidence × detector.weight × 100]  for all fired detectors
score = min(score, 100.0)
```

### Alert Levels

| Score Range | Alert Level | Action |
|-------------|-------------|--------|
| > 70 | HIGH | Auto-generate STR, Claude explanation, email alert |
| 40–70 | MEDIUM | Flag for investigator review |
| 20–40 | LOW | Log and monitor |
| < 20 | CLEAR | No action |

### Concurrent Execution
All 5 detectors run simultaneously via `ThreadPoolExecutor(max_workers=5)`. Total detection time equals the slowest single detector — not the sum of all five. Typical latency: 800ms–1.2s for a full score.

### Redis Caching
- Cache key: `risk:{account_id}`
- TTL: 300 seconds (5 minutes)
- Strategy: cache-first on `/alerts` and `/alerts/{id}`
- Implementation: Upstash REST API (no redis-py dependency, pure httpx)

---

## 8. AI Explanation Layer

### Why This Matters
A risk score of 94 means nothing to a bank investigator filing an STR. *"Account ACC0001 sent ₹47L to 4 shell accounts and received it back within 72 hours — classic round-trip fraud pattern"* — this is what gets the alert acted on.

### Claude Sonnet 4.5 Integration
- Called once per HIGH-risk alert (cost-optimised — skipped for MEDIUM/LOW)
- Generates 2–3 sentence plain English explanation
- Uses specific numbers from detector evidence
- Written for senior bank officers, not data scientists
- Cached in Redis alongside risk score (no repeat API calls)

### Prompt Design
```
You are a banking fraud analyst writing a Suspicious Transaction
Report (STR) explanation for FIU-IND submission.

Account: {account_id}
Risk Score: {score}/100

Fraud patterns detected:
- cycle_detection: Round-trip detected: Rs.47L cycled through 4 accounts in 72hrs (confidence 95%)
- structuring: 18 transfers under Rs.50K totalling Rs.3.2L in 24hrs (confidence 90%)

Recent transactions:
- Rs.12.0L transferred to ACC0002 at 2026-01-15T08:23:11 via NEFT

Write a clear, factual, 2-3 sentence explanation...
```

### Bonus: Tavily News Context
Before calling Claude, Susanoo searches for recent financial fraud news matching the detected pattern. This makes the AI explanation contextually aware of known fraud schemes and mentions if the pattern matches a current investigation.

### Bonus: Mem0 Historical Memory
After every HIGH alert, the case is stored in Mem0. Before generating the next explanation, similar historical cases are retrieved and passed to Claude as context — the agent learns from every fraud it detects.

---

## 9. LangGraph Agent Orchestration

### Why LangGraph
The 5 detectors are not independent. If cycle detection fires, every account in that ring should immediately be scored. This is stateful, graph-based reasoning — exactly what LangGraph is built for.

### Agent State
```python
class FraudState(TypedDict):
    account_id:          str
    transactions:        List[dict]
    cycle_result:        dict
    structuring_result:  dict
    layering_result:     dict
    dormant_result:      dict
    mule_result:         dict
    risk_score:          float
    alert_level:         str
    ai_explanation:      str
    related_accounts:    List[str]   # extracted from cycle ring
    escalate:            bool
    cascade_scores:      List[dict]  # ring member scores
```

### Agent Graph Flow
```
[cycle] → [structuring] → [layering] → [dormant] → [mule]
                                                        ↓
                                                   [cascade]   ← scores all ring members
                                                        ↓
                                                    [score]
                                                        ↓
                                          ┌─────────────────────────┐
                                          │  decide_escalation()    │
                                          └─────────────────────────┘
                                         /           |              \
                              [urgent_alert]   [standard_alert]    [END]
                              (mule+cycle)      (score > 70)     (score ≤ 70)
```

### Cascade Detection
When cycle detection fires and identifies a fraud ring (e.g., ACC0001→ACC0002→ACC0003→ACC0001), the cascade node automatically runs all 5 detectors on ACC0002 and ACC0003. If any ring member scores HIGH, the main account's score is boosted by +10 and the ESCALATE flag is raised.

### Escalation Logic
- Mule detector fires **AND** cycle detector fires → `escalate = True`
- Escalated alerts get URGENT prefix in AI explanation
- Ring member count included in explanation: *"CRITICAL: 3 ring members also flagged as HIGH risk."*

---

## 10. Zero-Touch STR Generation

### Settlement Flow
```
1. Transaction arrives (Kafka consumer or POST /ingest)
        ↓
2. Neo4j graph updated (MERGE nodes + CREATE edge)
        ↓
3. All 5 detectors run concurrently (ThreadPoolExecutor)
        ↓
4. LangGraph agent: cascade scoring on ring members
        ↓
5. Composite risk score computed
        ↓
6. If HIGH: Claude generates plain English STR narrative
        ↓
7. Risk score + AI explanation cached in Redis (5 min TTL)
        ↓
8. Neo4j node updated: risk_score + alert_level
        ↓
9. If HIGH: n8n pipeline triggered (email + Notion log)
        ↓
10. Investigator opens dashboard → STR PDF pre-generated → one-click approve
```

### STR PDF Contents (ReportLab)
- FIU-IND header with report date and institution
- Account ID, risk score, alert level
- AI Analysis Summary (Claude-generated narrative)
- Fraud Patterns Detected table (pattern, confidence %, evidence)
- Recent Transactions table (txn ID, counterparty, amount, date, channel)
- Confidentiality footer

### PDF Generation Time
< 3 seconds for a typical HIGH-risk account with 10 transactions.

---

## 11. Fraud Defense & Graph Intelligence

### Hyper-Local Graph Analysis
GraphShield does not just score individual accounts — it scores the entire network around them. A clean account connected to 4 HIGH-risk accounts gets flagged via mule detection. The graph sees what individual account analysis misses.

### Duplicate Detection
Before caching a new risk score, the system checks Redis for an existing score within the TTL window. Duplicate scoring is prevented — the same account cannot be scored twice within 5 minutes unless explicitly rescored via `/alerts/{id}/rescore`.

### Query Timeout Protection
Every Neo4j query has an explicit timeout:
- Cycle detection: 5 seconds
- Structuring: 3 seconds
- Layering: 3 seconds
- Dormant: 3 seconds
- Mule: 4 seconds

On timeout, the detector returns `fired=False` with evidence `"Query timeout — account flagged for manual review"`. The scorer never fails due to a slow query.

### Bonus: n8n Visual Audit Trail
Every HIGH-risk alert triggers an n8n webhook that:
1. Logs the case to a Notion database (case ID, account, score, timestamp)
2. Sends an email to the fraud team via Resend
3. Creates a visible, auditable pipeline diagram for regulators

---

## 12. Tech Stack

### Frontend
| Technology | Purpose |
|-----------|---------|
| React 18 | SPA framework |
| Vite 5 | Build tool |
| Tailwind CSS | Dark theme styling (#0A1628) |
| Cytoscape.js | Fraud ring graph visualization |
| cytoscape-cose-bilkent | Physics-based graph layout |
| Tremor React | AI explanation callout cards |
| Lucide React | Icon library |
| Axios | HTTP client |

### Backend
| Technology | Purpose |
|-----------|---------|
| FastAPI (Python 3.11) | REST API |
| Neo4j 5.15 | Graph database for transaction networks |
| Upstash Redis | Serverless risk score cache |
| Kafka / kafka-python | Real-time transaction streaming |
| httpx | Async HTTP for Redis REST API |
| ReportLab | STR PDF generation |
| LangGraph | Stateful fraud detection agent |
| langchain-anthropic | Claude integration for LangGraph |

### AI / ML
| Service | Purpose | Mode |
|---------|---------|------|
| Claude Sonnet 4.5 (Anthropic) | STR narrative generation | Real |
| LangGraph | Agent orchestration + cascade detection | Real |
| Tavily | Financial news context for AI explanations | Real |
| Mem0 | Agent memory — learns from past fraud cases | Real |

### External Services
| Service | Purpose | Mode |
|---------|---------|------|
| Resend | Email alerts for HIGH-risk accounts | Sandbox |
| n8n | Visual audit workflow | Local |

### Infrastructure
| Technology | Purpose |
|-----------|---------|
| Docker + Docker Compose | Local full-stack deployment |
| Railway | Backend production hosting |
| Vercel | Frontend production hosting |
| Neo4j AuraDB | Cloud graph database (production) |

---

## 13. System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    React Dashboard (Vercel)                       │
│                                                                   │
│  AlertList (left) | GraphView — Cytoscape.js (centre)            │
│  NodePanel — AI explanation + STR PDF button (right)             │
│                                                                   │
│  Live Risk: Cytoscape fraud ring with cose-bilkent layout        │
│  STR PDF: ReportLab — downloads in < 3 seconds                   │
└──────────────────────────┬──────────────────────────────────────┘
                           │ HTTPS / REST
┌──────────────────────────▼──────────────────────────────────────┐
│                  FastAPI Backend (Railway)                        │
│                                                                   │
│  /alerts    /ingest    /graph    /report    /health               │
│                                                                   │
│  ┌──────────────────┐  ┌──────────────────┐  ┌───────────────┐  │
│  │  5 Detectors     │  │  LangGraph Agent │  │  Claude AI    │  │
│  │  ThreadPoolExec  │  │  Cascade scoring │  │  STR narrative│  │
│  │  Concurrent run  │  │  Ring detection  │  │  Sonnet 4.5   │  │
│  └──────────────────┘  └──────────────────┘  └───────────────┘  │
│                                                                   │
│  ┌─────────────────────────────────────────────────────────────┐ │
│  │              Kafka Consumer (background thread)             │ │
│  │  transaction arrives → Neo4j insert → run_all_detectors    │ │
│  └─────────────────────────────────────────────────────────────┘ │
└──────┬──────────────┬──────────────┬──────────────┬─────────────┘
       │              │              │              │
   Neo4j Aura     Upstash         Tavily         Mem0
   Graph DB       Redis Cache     News API       Agent Memory
   (Render)       5-min TTL       Fraud context  Case history
                                       │
                                   Anthropic
                                   Claude Sonnet 4.5
                                   STR narratives
                                       │
                                   Resend + n8n
                                   Email alerts
                                   Audit trail
```

---

## 14. Repository Structure

```
graphshield/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── alerts.py          # GET /alerts — Redis cache-first, list HIGH accounts
│   │   │   ├── graph.py           # GET /graph/{id} — Cytoscape.js subgraph, deduped nodes
│   │   │   ├── ingest.py          # POST /ingest — store txn + run detectors + cache
│   │   │   └── report.py          # POST /report/str — ReportLab STR PDF generation
│   │   ├── agent/
│   │   │   └── fraud_graph.py     # LangGraph agent: cascade detection + escalation routing
│   │   ├── ai/
│   │   │   └── explainer.py       # Claude Sonnet 4.5 STR narrative + Tavily + Mem0
│   │   ├── detectors/
│   │   │   ├── cycle.py           # Round-trip detection (3–6 hops, 72hr window)
│   │   │   ├── structuring.py     # Smurfing detection (<₹50K × 5+ in 24hrs)
│   │   │   ├── layering.py        # Rapid dispersion (5+ unique accounts in 60 min)
│   │   │   ├── dormant.py         # Dormant account reactivation with high-value txn
│   │   │   ├── mule.py            # Mule network (2+ HIGH-risk neighbors within 2 hops)
│   │   │   └── scorer.py          # ThreadPoolExecutor concurrent run + composite score
│   │   ├── graph/
│   │   │   ├── neo4j_client.py    # Neo4j driver with timeout + schema setup
│   │   │   └── loader.py          # MERGE accounts + CREATE transaction edges
│   │   ├── kafka/
│   │   │   └── consumer.py        # Background Kafka consumer thread
│   │   ├── models/
│   │   │   └── schemas.py         # Pydantic: Transaction, DetectorResult, RiskScore
│   │   ├── bonus/
│   │   │   ├── tavily_news.py     # Financial news context for AI explanations
│   │   │   ├── mem0_memory.py     # Agent memory — learn from past fraud cases
│   │   │   ├── resend_alerts.py   # Email alerts for HIGH-risk accounts
│   │   │   └── n8n_workflow.py    # Visual audit pipeline trigger
│   │   └── main.py                # FastAPI app + CORS + router includes + startup
│   ├── data/
│   │   ├── generate.py            # Faker: 500 accounts + 10,000 transactions
│   │   └── demo_setup.py          # Pre-load 5 fraud scenarios (ACC0001–ACC0005)
│   ├── tests/
│   │   ├── test_detectors.py      # Unit tests for all 5 detectors
│   │   └── test_integration.py    # End-to-end: ingest → score → alert
│   ├── .env.example               # All required env vars documented
│   ├── Dockerfile                 # Python 3.11 + uvicorn
│   └── requirements.txt           # All Python dependencies pinned
├── frontend/
│   └── src/
│       ├── api/
│       │   └── graphshield.js     # Axios client for all backend endpoints
│       ├── components/
│       │   ├── AdvancedDashboard.jsx  # 3-column layout: alerts | graph | panel
│       │   ├── AlertList.jsx          # Risk badges + progress bars + selection
│       │   ├── GraphView.jsx          # Cytoscape.js + cose-bilkent + pulse animation
│       │   ├── NodePanel.jsx          # Account detail + AI explanation + STR button
│       │   └── RiskBadge.jsx          # Colour-coded HIGH/MEDIUM/LOW/CLEAR badge
│       ├── App.jsx                    # Root component + routing
│       └── main.jsx                   # Vite entry point
├── docker-compose.yml             # Neo4j + Redis + Kafka + Backend + Frontend
├── .gitignore
└── README.md
```

---

## Changelog

### Latest Updates
- **LangGraph Agent** — Full stateful fraud detection pipeline with cascade scoring. When a fraud ring is detected, all ring members are automatically scored and their risk propagates back to the primary account.
- **Claude Sonnet 4.5** — AI-generated STR narratives for every HIGH-risk alert. Plain English, specific numbers, written for bank investigators not data scientists.
- **Cascade Detection** — Ring member scoring: if ACC0001→ACC0002→ACC0003→ACC0001 is detected, ACC0002 and ACC0003 are automatically scored. Max ring score boosts primary account by +10.
- **Upstash Redis Caching** — REST API-based caching (no redis-py). 5-minute TTL on all risk scores. Sub-100ms response on cache hits.
- **Cytoscape cose-bilkent** — Upgraded graph layout from basic cose to physics-based cose-bilkent. Fraud rings now visually cluster with animated spring layout.
- **Tremor AI Callout** — Claude-generated explanation displayed as a professional Tremor Callout card in NodePanel. Judges see the AI output immediately.
- **Timeout Protection** — Every Neo4j query has an explicit timeout (3–5 seconds). Detector never hangs. Timeout returns `fired=False` with manual review flag.
- **Bonus: Tavily** — Financial news context injected into Claude prompt before STR generation. AI explanation references real-world fraud patterns.
- **Bonus: Mem0** — Agent memory stores every HIGH-risk case. Historical similar cases retrieved and passed to Claude as context on subsequent alerts.
- **Bonus: n8n** — Visual audit workflow triggered on every HIGH alert. Logs to Notion + sends email via Resend. Addresses rubric criterion on auditability.

---

## Conclusion

GraphShield — "The Unseen Eye" — addresses a real, unmet need in Indian banking: automated, explainable, graph-native fraud detection with zero-touch STR generation.

By combining **Neo4j graph analytics**, **5 concurrent parametric detectors**, **LangGraph cascade agent**, **Claude AI narrative generation**, **Upstash Redis caching**, **Cytoscape.js visualization**, and **ReportLab STR PDF generation**, it delivers a system that is:

- **Fast** — Full detection in < 1.5 seconds via concurrent execution
- **Accurate** — Graph-native cycle detection catches rings that account-level analysis misses
- **Explainable** — Every alert has a plain English reason. No black box.
- **Zero-touch** — Transaction in → STR out. Investigator reviews, not writes.
- **Scalable** — Redis caching, async FastAPI, Kafka streaming, Docker-ready
- **Auditable** — n8n visual pipeline, PDF reports, complete evidence trail
- **Intelligent** — LangGraph agent learns from ring structure. Mem0 learns from history.

---

*Built for iDEA 2.0 Hackathon 2026 | Team DOWN_THE_TOWN | PS3*
*"The Unseen Eye — Seeing fraud rings before investigators can blink."*
