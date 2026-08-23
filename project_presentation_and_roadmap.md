# 🚀 Gmail AI Agent & Job Opportunity Auto-Responder
> **An Intelligent Autonomous Email Processing & Recruiter Response Platform**

---

## 🎯 Executive Summary & Product Vision

**What We Are Building**:
An intelligent, AI-powered email management and automation copilot designed for modern software engineers, tech professionals, and active job seekers. 

The platform connects directly to **Google Gmail via OAuth 2.0**, leverages **Google Gemini 2.0 Flash AI & Text Embeddings** to analyze incoming email intent, automatically tags **Job Opportunities**, and drafts/sends personalized, high-converting candidate responses based on the user's resume profile and technical skills.

---

## 🔥 Key Accomplishments & Features Achieved So Far

```
┌─────────────────────────────────────────────────────────────────────────┐
│                        REACT ANALYTICS DASHBOARD                        │
│  (Real-Time KPIs, Category Graphs, Auto-Reply Editor, AI Playground)    │
└────────────────────────────────────┬────────────────────────────────────┘
                                     │ REST API
┌────────────────────────────────────▼────────────────────────────────────┐
│                       FASTAPI BACKEND SERVICE                           │
├────────────────────────────────────┬────────────────────────────────────┤
│  Gmail OAuth 2.0 Ingestion Pipeline│  Google Gemini 2.0 Flash AI Engine│
│  • Gmail API (v1) Sync             │  • Zero-shot Text Classifier       │
│  • Multi-part HTML/Text Parsing    │  • Confidence Score & Reasoning    │
│  • Thread & RFC Date Preservation  │  • Personalized Reply Generator    │
├────────────────────────────────────┼────────────────────────────────────┤
│  Smart Auto-Reply Pipeline         │  Hybrid Vector Fallback            │
│  • Candidate Resume Interpolation  │  • Sentence-Transformers Embeddings │
│  • Draft Queue / Immediate Mode    │  • Cosine Similarity Anchor System │
└────────────────────────────────────┴────────────────────────────────────┘
```

### 1. **Live Gmail API OAuth 2.0 Integration**
- Built an end-to-end OAuth 2.0 authorization pipeline (`google-auth-oauthlib`, `google-api-python-client`).
- Support for `Client ID` and `Client Secret` configuration directly from the UI settings.
- Robust scope handling (`gmail.readonly`, `gmail.send`, `gmail.compose`) with automatic token storage and refresh.
- Fetches real-time inbox messages, extracting full bodies, headers, sender emails, and exact timestamps.

### 2. **Google Gemini 2.0 Flash AI & Embedding Engine**
- **Zero-Shot Categorization**: Classifies emails into 5 distinct categories:
  - 💼 **Job Opportunity** *(Recruiter outreach, interview invitations, compensation offers)*
  - 📰 **Newsletter / Digest**
  - 📢 **Promotional / Marketing**
  - ⚙️ **Operational / Work**
  - 💬 **Personal / General**
- **Rich AI Output**: Returns confidence score percentage, reasoning breakdown, key topics, identified recruiter/company name, and compensation context.
- **Hybrid Local Fallback**: Uses local TF-IDF / sentence vector embeddings if Gemini API key is offline, ensuring 100% uptime.

### 3. **Smart Auto-Reply Execution Pipeline**
- **Dynamic Profile Interpolation**: Automatically injects candidate metadata (*Name, Role, Experience Years, Tech Stack, Portfolio URL, Notice Period*) into response templates.
- **Safety Modes**: Supports **Draft Queue Mode** (saves draft directly in Gmail inbox for manual review) and **Auto Send Mode** (instant dispatch).

### 4. **React Analytics & Control Dashboard**
- **Inbox & Tagged Feed**: Real-time category filtering, instant search, confidence indicators, and email inspector modal.
- **Analytics & KPIs**: Dynamic metric cards (*Total Processed, Job Opportunity %, Auto-Replied Count, Avg Confidence*), category distribution charts, and confidence histograms.
- **AI Embedding Playground**: Interactive playground to paste custom email text and test real-time classification predictions.
- **Settings & Google Auth Manager**: Full configuration control for API credentials, auto-reply rules, and candidate resume templates.

---

## 🛠️ Technology Stack

| Layer | Technology Used | Description |
| :--- | :--- | :--- |
| **Backend API** | `Python 3.14` + `FastAPI` + `Uvicorn` | Asynchronous RESTful API framework |
| **AI / LLM Engine** | `Google Gemini 2.0 Flash` + `google-genai` | Free-tier SOTA LLM for classification & generation |
| **NLP & Embeddings** | `Sentence-Transformers` + `Scikit-Learn` | Local vector embedding fallback |
| **Email Protocol** | `Gmail API (v1)` + `Google OAuth 2.0` | Official Google API for reading & sending emails |
| **Database** | `SQLite` via `SQLAlchemy` | Relational persistence for emails, settings, and logs |
| **Frontend UI** | `React 18` + `Tailwind CSS` | Modern glassmorphic dashboard design system |
| **UI Components** | `Chart.js` + `Lucide Icons` | Data visualizations and sleek iconography |

---

## 🗺️ Roadmap to Production: Taking the Project Live

To deploy this project to production and share it live with users, we will execute the following phase-by-phase roadmap:

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│     Phase 1     │───>│     Phase 2     │───>│     Phase 3     │───>│     Phase 4     │
│ Cloud Backend   │    │ Frontend Host   │    │ OAuth Verify    │    │ Automation &    │
│ Containerize    │    │ & Custom Domain │    │ & Security Audit│    │ Push Alerts     │
└─────────────────┘    └─────────────────┘    └─────────────────┘    └─────────────────┘
```

### Phase 1: Containerization & Cloud Backend Deployment
- **Dockerization**: Create production `Dockerfile` and `docker-compose.yml` bundling FastAPI, Uvicorn, and SQLite/PostgreSQL.
- **Cloud Hosting**: Deploy backend to **Render**, **Railway**, **AWS EC2**, or **Google Cloud Run**.
- **Database Upgrade**: Migrate from local SQLite to managed **PostgreSQL** (AWS RDS or Supabase) for multi-tenant scalability.

### Phase 2: Frontend Production Deployment & Custom Domain
- **Static Hosting**: Deploy React frontend to **Vercel**, **Netlify**, or **AWS CloudFront/S3**.
- **SSL & Domain**: Configure custom HTTPS domain (e.g., `https://gmail-ai-copilot.dev`).
- **Production Environment Variables**: Secure API base URL and CORS origins.

### Phase 3: Google Cloud OAuth Verification & Production Approval
- **OAuth Consent Verification**: Submit Google Cloud Project for official Google Verification to remove the "Unverified App" screen.
- **Privacy Policy & Terms**: Publish compliant Privacy Policy page explaining Gmail read/send scope usage.
- **Production HTTPS Redirect URIs**: Update OAuth authorized redirect URIs to point to the production domain.

### Phase 4: Automated Background Ingestion & Real-Time Alerts
- **Periodic Background Sync**: Implement **Celery + Redis** or **APScheduler** background worker to automatically poll user inboxes every 5 minutes.
- **Push & Chat Notifications**: Send instant **Telegram**, **Slack**, or **WebPush** notifications whenever a high-confidence recruiter email or job offer is detected.
- **RAG Resume Matching**: Allow users to upload PDF resumes; use Gemini File API / Embeddings for deep match scoring between job descriptions and candidate skills.

---

## 📸 Presentation Summary Matrix

| Metric / Feature | Current Milestone | Target Production State |
| :--- | :--- | :--- |
| **Email Processing** | Manual & On-Demand Sync (50 emails/batch) | Automated Background Cron (Every 5 mins) |
| **Supported Inboxes** | Gmail API (OAuth 2.0) | Gmail API + Outlook / IMAP Multi-Account |
| **AI Classifier** | Gemini 2.0 Flash + Local Embeddings | Gemini 2.0 Flash + RAG PDF Resume Parser |
| **Response Dispatch** | Draft Queue & Simulated Send | Verified Gmail API Direct Sending |
| **Hosting Environment**| Local Development (`localhost:8000`) | Production Cloud (Vercel + Google Cloud Run) |
