# CareerPilot — Agentic AI Job Search & Career Optimization Platform

> **CareerPilot is an enterprise-grade Agentic AI platform that acts as an autonomous personal career assistant. Powered by multi-agent workflow orchestration, Retrieval-Augmented Generation (RAG), embeddings, and MongoDB Atlas Vector Search, CareerPilot analyzes resumes, computes transparent 6-factor job-match telemetry, simulates career skill progression, tailors application materials with side-by-side visual diffs, and conducts live AI mock interviews.**

---

## 🚀 Flagship AI Capabilities & Architecture

```
User (Browser / Mobile)
       │
       ▼
React 18 + Tailwind CSS SPA (Vite, Lucide, Recharts, Dark/Light Theme)
       │ (REST / JSON / JWT)
       ▼
Django REST Framework Enterprise API Layer
       │
   ┌───┴────────────────────────────────────────┐
   │ Authentication & Multi-Tenant User Isolation│
   └───┬────────────────────────────────────────┘
       ▼
LangGraph Multi-Agent Orchestrator
   ├── 1. Universal Resume Parsing Agent (500+ Skill Taxonomy & Tokenizer)
   ├── 2. Market Ingestion & Connector Layer (Manual / URL / Live Seed)
   ├── 3. Deterministic 6-Factor Matching Engine (Skills, Exp, Role, Loc, Sal, Semantic)
   ├── 4. "What-If" Skill Simulator & Market Projection Engine
   ├── 5. AI Resume Tailor with Side-by-Side Visual Diff Inspector
   ├── 6. Multi-Channel Recruiter Outreach & LinkedIn InMail Generator
   ├── 7. Interactive AI Mock Interview Simulator (Real-Time 4-Axis Scoring)
   └── 8. Conversational Career Copilot with Live RAG Execution Trace
       │
       ▼
Hybrid RAG Engine (Semantic Chunking + Embeddings + Grounding Guardrails)
       │
       ▼
MongoDB Atlas (Document Collections & Native $vectorSearch Index)
```

---

## 🌟 Key Features

### 1. 🎤 Interactive AI Mock Interview Simulator
- Real-time scoring on 4 distinct dimensions:
  - **Technical Depth & Domain Accuracy** (0-100)
  - **STAR Framework Structuring** (Situation, Task, Action, Result) (0-100)
  - **Communication Clarity & Conciseness** (0-100)
  - **Role & Company Alignment** (0-100)
- Delivers actionable strengths, improvement points, and exemplar model answers tailored to the target company.

### 2. ✨ AI Resume Tailor with Visual Side-by-Side Diff
- 1-Click job tailoring grounded strictly in the candidate's authentic experience without hallucinating credentials.
- Side-by-side diff inspector highlighting added ATS keywords, quantified action verbs, and projected ATS score delta (e.g. `+18 pts`).
- Instant 1-click clipboard export for full tailored markdown resumes.

### 3. 🧪 Interactive "What-If" Career Skill Simulator
- Test adding new skills (e.g., *Kubernetes, Kafka, AWS, PyTorch, LangGraph*).
- Real-time calculation of average market match gain, newly unlocked high-affinity roles ($\ge 75\%$), and projected annual salary uplift.

### 4. 🛰️ Multi-Agent RAG Telemetry & Vector Chunk Inspector
- Real-time visualization of the 5-stage agent execution pipeline inside the Career Assistant chat.
- Inspect exact vector chunks retrieved from MongoDB Atlas with cosine similarity matching percentages.

### 5. 📨 Multi-Channel Recruiter Outreach & LinkedIn InMail Generator
- Automatically drafts:
  - LinkedIn Recruiter InMail ($< 100$ words)
  - Hiring Manager Direct Pitch
  - Peer Employee Referral Request Note
  - Post-Interview Thank You & Follow-Up Note

### 6. ☀️ Dynamic Light & Dark Mode System
- High-contrast visual design supporting both deep obsidian dark workspace and crisp light editorial aesthetic.

---

## 🛠️ Technology Stack

- **Frontend**: React 18, Vite, Tailwind CSS, React Router v6, Recharts, Lucide Icons, Axios.
- **Backend**: Python 3.13, Django 5.1, Django REST Framework, PyJWT, Bcrypt, PyMongo, Pydantic.
- **AI & RAG Engine**: Gemini / OpenAI SDK / Local Fallback, LangGraph agent workflows, Vector Similarity Retrieval.
- **Database**: MongoDB Atlas (native `$vectorSearch` with automatic offline in-memory fallback).

---

## 💻 Local Quickstart Guide

### 1. Prerequisites
- Node.js 18+ and Python 3.11+
- Git

### 2. Backend Setup
```bash
cd backend
python -m venv venv
# On Windows:
.\venv\Scripts\activate
# On Linux/macOS:
source venv/bin/activate

pip install -r requirements.txt
python manage.py seed_demo_data
python manage.py runserver 8000
```
Backend API will be live at `http://127.0.0.1:8000`.

### 3. Frontend Setup
```bash
cd frontend
npm install
npm run dev
```
Frontend workspace will be live at `http://localhost:3000`.

### 4. Automated Tests
```bash
cd backend
python manage.py test core
```

---

## 🚢 Deployment Guide (GitHub, Netlify & Render)

### Step 1: Push to GitHub
```bash
# In project root:
git init
git add .
git commit -m "feat: CareerPilot Flagship Agentic AI Platform"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/careerpilot.git
git push -u origin main
```

### Step 2: Deploy Frontend on Vercel (or Netlify)

#### Option A: Deploy to Vercel (Recommended)
1. Log in to [Vercel](https://vercel.com/) with your GitHub account.
2. Click **"Add New..."** $\rightarrow$ **"Project"** $\rightarrow$ choose your `careerpilot` repository.
3. Configure the build settings:
   - **Framework Preset**: `Vite`
   - **Root Directory**: Click "Edit" and choose `frontend` (or keep `./` since root `vercel.json` is pre-configured).
   - **Build Command**: `npm run build`
   - **Output Directory**: `dist`
4. (Optional) Under **Environment Variables**, add:
   - `VITE_API_URL` = `https://your-backend-service.onrender.com/api` (Leave empty for local proxy)
5. Click **"Deploy"**. Vercel will build and deploy the SPA instantly, with `vercel.json` providing seamless client-side routing.

#### Option B: Deploy to Netlify
1. Log in to [Netlify](https://app.netlify.com/).
2. Click **"Add new site"** $\rightarrow$ **"Import an existing project"** $\rightarrow$ select your GitHub repository.
3. Configuration settings:
   - **Base directory**: `frontend`
   - **Build command**: `npm run build`
   - **Publish directory**: `dist`
4. Under **Environment variables**, add:
   - `VITE_API_URL` = `https://your-backend-service.onrender.com/api`
5. Click **"Deploy site"**. Netlify will build and deploy the SPA with all routing rules handled by `_redirects` and `netlify.toml`.

### Step 3: Deploy Backend on Render (or Railway / Fly.io)
1. Log in to [Render](https://render.com/).
2. Click **"New +"** $\rightarrow$ **"Web Service"** $\rightarrow$ connect your GitHub repo.
3. Configuration settings:
   - **Root Directory**: `backend`
   - **Environment**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn config.wsgi --bind 0.0.0.0:$PORT`
4. Under **Environment Variables**, add:
   - `SECRET_KEY` = `your-secure-django-secret-key`
   - `DEBUG` = `False`
   - `ALLOWED_HOSTS` = `*`
   - `MONGODB_URI` = `mongodb+srv://<user>:<password>@cluster0.mongodb.net/careerpilot?retryWrites=true&w=majority`
   - `LLM_PROVIDER` = `gemini` (or `openai` or `local`)
   - `LLM_API_KEY` = `your-api-key`
5. Click **"Create Web Service"**.

---

## 🔒 Security & Anti-Hallucination Guardrails

- **Zero-Hallucination Policy**: All agent synthesis is strictly grounded in candidate-supplied profile documents and verified vector chunks.
- **Multi-Tenant User Isolation**: Every database collection, memory buffer, and vector search filter enforces strict `user_id` query constraints.
- **Prompt Injection Defense**: Sanitization filters strip override signatures prior to embedding and LLM context assembly.

---

## 📄 License
MIT License. Built with passion as a flagship Agentic AI & Machine Learning project.
