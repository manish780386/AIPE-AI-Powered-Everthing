# ✦ AIPE Platform — AI Powered Everything

<div align="center">

![AIPE Platform](https://img.shields.io/badge/AIPE-Platform-7c6ff7?style=for-the-badge&logo=robot&logoColor=white)
![Django](https://img.shields.io/badge/Django-5.0.6-092e20?style=for-the-badge&logo=django&logoColor=white)
![React](https://img.shields.io/badge/React-18.3-61dafb?style=for-the-badge&logo=react&logoColor=black)
![OpenAI](https://img.shields.io/badge/OpenAI-GPT--4o--mini-10a37f?style=for-the-badge&logo=openai&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)

**Resume Analysis · Code Review · Interview Prep · Study Planning**

*One intelligent platform to accelerate your career — built for students and professionals.*

</div>

---

## 🌟 Overview

AIPE (AI Powered Everything) is a full-stack web application that integrates advanced AI capabilities to assist users with:

- 📄 **Resume Analyzer** — Upload PDF, get AI score + improvement suggestions
- 💻 **Code Analyzer** — Paste code, get bugs, security issues, optimizations
- 🎤 **Interview Coach** — Live AI interview simulation via WebSocket
- 📅 **Study Planner** — Enter goals, get AI-generated personalized timetable

---

## 🛠️ Tech Stack

### Frontend
| Technology | Purpose |
|-----------|---------|
| React 18 + Vite | UI Framework |
| React Router v6 | Navigation |
| Axios | API Communication |
| CSS Variables | Design System |

### Backend
| Technology | Purpose |
|-----------|---------|
| Django 5.0 | Web Framework |
| Django REST Framework | REST API |
| SimpleJWT | Authentication |
| Django Channels + Daphne | WebSocket / ASGI |
| Celery | Background Tasks |
| SQLite / PostgreSQL | Database |

### AI & Integrations
| Technology | Purpose |
|-----------|---------|
| OpenAI GPT-4o-mini | AI Engine |
| Razorpay | Payments |
| AWS S3 / Cloudinary | File Storage |

---

## 📁 Project Structure

```
AIPE-Platform/
├── backend/                    # Django Backend
│   ├── manage.py
│   ├── requirements.txt
│   ├── .env.example
│   ├── backend/                # Django config
│   │   ├── settings.py
│   │   ├── urls.py
│   │   ├── asgi.py             # WebSocket config
│   │   └── celery.py
│   └── apps/
│       ├── authentication/     # JWT Auth + User Model
│       ├── resume_analyzer/    # Resume AI
│       ├── code_analyzer/      # Code AI
│       ├── interview_prep/     # Interview AI + WebSocket
│       ├── study_planner/      # Study Plan AI
│       ├── notifications/      # Real-time notifications
│       └── payments/           # Razorpay integration
│
└── frontend/                   # React Frontend
    ├── package.json
    ├── vite.config.js
    └── src/
        ├── App.jsx             # React Router
        ├── api/index.js        # Axios + JWT interceptors
        ├── context/
        │   ├── AuthContext.jsx
        │   └── ToastContext.jsx
        ├── components/
        │   └── layout/
        │       ├── Sidebar.jsx
        │       └── AppLayout.jsx
        └── pages/
            ├── auth/           # Login, Register
            ├── dashboard/      # Dashboard
            ├── resume/         # Resume Analyzer
            ├── code/           # Code Analyzer
            ├── interview/      # Interview Coach
            └── study/          # Study Planner
```

---

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/aipe-platform.git
cd aipe-platform
```

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate
# Activate (Mac/Linux)
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Setup environment
copy .env.example .env     # Windows
# cp .env.example .env     # Mac/Linux

# Edit .env and add your OpenAI API key
# OPENAI_API_KEY=sk-proj-your-key-here

# Run migrations
python manage.py makemigrations
python manage.py migrate

# Create admin user
python manage.py createsuperuser

# Start server (with WebSocket support)
daphne -p 8000 backend.asgi:application
```

### 3. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start dev server
npm run dev
```

### 4. Open Browser

```
Frontend:  http://localhost:3000
Backend:   http://localhost:8000
API Docs:  http://localhost:8000/api/docs/
Admin:     http://localhost:8000/admin/
```

---

## ⚙️ Environment Variables

Create `.env` file in the `backend/` folder:

```env
# Django
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# OpenAI (required for AI features)
OPENAI_API_KEY=sk-proj-your-openai-key
OPENAI_MODEL=gpt-4o-mini

# Mock AI (set True to test without OpenAI credit)
MOCK_AI=False

# Database (SQLite for dev, PostgreSQL for prod)
USE_POSTGRES=False

# Channels (InMemory for dev, Redis for prod)
USE_REDIS=False
REDIS_URL=redis://localhost:6379/0

# CORS
CORS_ALLOWED_ORIGINS=http://localhost:3000,http://127.0.0.1:3000

# Razorpay (optional)
RAZORPAY_KEY_ID=rzp_test_your_key
RAZORPAY_KEY_SECRET=your_secret

# AWS S3 (optional)
USE_S3=False

# Email
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
```

---

## 🔗 API Endpoints

### Authentication
```
POST   /api/auth/register/         Register new user
POST   /api/auth/login/            Login → JWT tokens
POST   /api/auth/logout/           Logout
POST   /api/auth/token/refresh/    Refresh access token
GET    /api/auth/me/               Get current user
PATCH  /api/auth/me/               Update profile
GET    /api/auth/me/dashboard/     Dashboard stats
```

### Resume Analyzer
```
POST   /api/resume/upload/         Upload PDF → AI analysis
GET    /api/resume/                List all analyses
GET    /api/resume/<id>/           Full analysis result
GET    /api/resume/<id>/status/    Poll status
DELETE /api/resume/<id>/delete/    Delete
```

### Code Analyzer
```
POST   /api/code/review/           Submit code → AI review
GET    /api/code/                  List all reviews
GET    /api/code/<id>/             Full review result
GET    /api/code/<id>/status/      Poll status
```

### Interview Coach
```
POST   /api/interview/session/           Create session
GET    /api/interview/sessions/          List sessions
GET    /api/interview/sessions/<id>/     Session detail
WS     /ws/interview/<id>/?token=<jwt>   Live WebSocket chat
```

### Study Planner
```
POST   /api/study/plan/                Generate plan
GET    /api/study/plans/               List plans
GET    /api/study/plans/<id>/          Plan detail
POST   /api/study/plans/<id>/log/      Log completed day
```

### Payments
```
GET    /api/payments/plans/            Available plans
POST   /api/payments/create-order/     Create Razorpay order
POST   /api/payments/verify/           Verify payment
GET    /api/payments/history/          Payment history
```

---

## 🧪 Development Mode

### Test without OpenAI credit

Set in `.env`:
```env
MOCK_AI=True
```

All AI APIs will return realistic mock responses — no OpenAI API key needed.

### Run with regular runserver (no WebSocket)

```bash
python manage.py runserver
```

> Note: WebSocket (Interview feature) requires `daphne`. All other features work with `runserver`.

---

## 🚢 Production Deployment

### 1. Update `.env`
```env
DEBUG=False
SECRET_KEY=long-random-production-key
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com
USE_POSTGRES=True
USE_REDIS=True
MOCK_AI=False
USE_S3=True
```

### 2. Collect static files
```bash
python manage.py collectstatic
```

### 3. Run with Daphne
```bash
daphne -b 0.0.0.0 -p 8000 backend.asgi:application
```

### 4. Start Celery worker
```bash
celery -A backend worker --loglevel=info
```

---

## 📸 Features

| Feature | Description |
|---------|-------------|
| 🔐 JWT Auth | Secure login with auto token refresh |
| 📄 Resume AI | PDF upload, score 0-100, ATS check, keywords |
| 💻 Code AI | Multi-language, bugs, security, refactoring |
| 🎤 Interview | Live WebSocket chat, voice mode, session report |
| 📅 Study Plan | Week-by-week timetable, milestones, resources |
| 🔔 Notifications | Real-time push via WebSocket |
| 💳 Payments | Razorpay integration, plan upgrades |
| 📊 Dashboard | Usage stats, progress tracking |

---

## 🤝 Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the MIT License.

---

## 👨‍💻 Author

Built with ❤️ using React + Django + OpenAI

**GitHub:** [Manish Dange](https://github.com/manish780386/)

---

<div align="center">

⭐ **Star this repo if you found it helpful!** ⭐

</div>
