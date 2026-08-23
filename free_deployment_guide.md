# 🎁 100% Free Production Deployment Guide
> **Deploy your Gmail AI Job Classifier & Auto-Responder to Live Users for $0/month**

This guide details how to host both your **Python FastAPI Backend** and **React Frontend** using **100% free cloud tiers**, complete with SSL (`https://`), auto-deployments, and zero hosting costs.

---

## 🏗️ The 100% Free Cloud Architecture Stack

```
 ┌─────────────────────────────────────────────────────────────┐
 │                      VERCEL / NETLIFY                       │
 │    React Frontend Hosting (100% Free, Global CDN, SSL)     │
 │    URL: https://gmail-ai-classifier.vercel.app              │
 └──────────────────────────────┬──────────────────────────────┘
                                │ HTTPS REST API
 ┌──────────────────────────────▼──────────────────────────────┐
 │                      RENDER.COM / KOYEB                     │
 │    Python FastAPI Backend (100% Free Docker Container)      │
 │    URL: https://gmail-ai-backend.onrender.com               │
 └──────────────────────────────┬──────────────────────────────┘
                                │
 ┌──────────────────────────────┴──────────────────────────────┐
 │                      FREE CLOUD APIS                        │
 │  • Google Gemini 2.0 Flash API (Free Tier via AI Studio)    │
 │  • Gmail API v1 (Free Tier via Google Cloud Console)        │
 │  • SQLite / Supabase PostgreSQL (Free Tier)                 │
 └─────────────────────────────────────────────────────────────┘
```

---

## 🛠️ Step-by-Step Deployment Instructions

### 📌 PART 1: Deploy Backend for Free on Render.com (or Koyeb)

#### **Option A: Render.com (Recommended)**
1. **Create GitHub Repository**:
   - Push your code folder `smart-email-classifier` to a new GitHub repository (e.g. `github.com/your-username/gmail-ai-classifier`).

2. **Create Free Web Service on Render**:
   - Go to **[https://render.com/](https://render.com/)** and sign up for a free account.
   - Click **New +** -> Select **Web Service**.
   - Connect your GitHub repository.
   - Set the following settings:
     - **Name**: `gmail-ai-backend`
     - **Root Directory**: `backend`
     - **Environment**: `Docker` (or `Python 3`)
     - **Build Command**: `pip install -r requirements.txt`
     - **Start Command**: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
     - **Instance Type**: **Free ($0/mo)**

3. **Set Environment Variables on Render**:
   In Render Dashboard under **Environment**:
   - `PYTHON_VERSION`: `3.11`
   - `OAUTHLIB_RELAX_TOKEN_SCOPE`: `1`

4. **Click Deploy**:
   Render will build and deploy your backend. You will get a free HTTPS live URL:
   `https://gmail-ai-backend.onrender.com`

---

### 📌 PART 2: Update Google Cloud Console Redirect URIs

Once your backend is live at `https://gmail-ai-backend.onrender.com`:

1. Go to **[Google Cloud Console Credentials](https://console.cloud.google.com/apis/credentials)**.
2. Click on your **OAuth 2.0 Client ID**.
3. Under **Authorized redirect URIs**, click **+ ADD URI** and add your live production callback URL:
   `https://gmail-ai-backend.onrender.com/api/auth/google/callback`
4. Click **SAVE**.

---

### 📌 PART 3: Deploy React Frontend for Free on Vercel (or Netlify)

#### **Option A: Vercel (Recommended)**
1. Go to **[https://vercel.com/](https://vercel.com/)** and sign in with GitHub.
2. Click **Add New...** -> **Project**.
3. Import your GitHub repository `gmail-ai-classifier`.
4. Set **Root Directory**: `frontend/public` (or root).
5. Click **Deploy**.

Vercel will give you a free production domain:
`https://gmail-ai-classifier.vercel.app`

---

### 📌 PART 4: Summary of Free Tiers Used

| Resource | Free Provider | Free Tier Allowance | Monthly Cost |
| :--- | :--- | :--- | :--- |
| **Frontend Hosting** | **Vercel / Netlify** | Unlimited Bandwidth & SSL | **$0.00** |
| **Backend Hosting** | **Render.com / Koyeb** | 750 free compute hours/month | **$0.00** |
| **AI LLM Model** | **Google Gemini 2.0 Flash** | 1,500 free requests / day | **$0.00** |
| **Email Protocol** | **Gmail API (v1)** | Unlimited personal usage | **$0.00** |
| **Total Monthly Cost** | | | **$0.00 / mo** |

---

## ⚡ Quick Start Check for Deployment

To test locally before deploying to Render/Vercel:
```bash
# Docker local test build
cd backend
docker build -t gmail-ai-backend .
docker run -p 8000:8000 gmail-ai-backend
```
