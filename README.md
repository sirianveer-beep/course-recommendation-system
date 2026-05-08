# CourseAI — Course Recommendation System

A Django-based learning platform with AI-powered course recommendations, gamification, quizzes, and a teacher dashboard.

## Features

- Content-based + collaborative filtering recommendations (TF-IDF + cosine similarity)
- Google OAuth login via django-allauth
- Course enrollment, lesson progress tracking, and certificates
- Quiz system with scoring and badges
- Leaderboard with points and levels
- Blog, newsletter (weekly cron), and notifications
- AI Course Generator (template-based)
- Chatbot assistant
- Teacher dashboard
- Wishlist / bookmarks
- Discussion / comments per course
- Multilingual support (EN, HI, TA, TE, FR, DE, ES, AR)
- SMS notifications via Twilio (optional)

## Setup

### 1. Clone and create a virtual environment

```bash
git clone <repo-url>
cd course-recommendation-system
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure environment variables

Copy `.env` and fill in your values:

```bash
cp .env .env.local   # or just edit .env directly
```

Generate a secret key:

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Required `.env` values:

| Key | Description |
|---|---|
| `SECRET_KEY` | Django secret key (generate a fresh one) |
| `DEBUG` | `True` for development, `False` for production |
| `ALLOWED_HOSTS` | Comma-separated, e.g. `localhost,127.0.0.1` |
| `GEMINI_API_KEY` | Google Gemini API key (optional — chatbot uses rule-based fallback) |
| `EMAIL_HOST_USER` | Gmail address for sending emails |
| `EMAIL_HOST_PASSWORD` | Gmail App Password (not your regular password) |

Twilio keys (`TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, `TWILIO_PHONE_NUMBER`) are optional — SMS is skipped if they are blank.

### 3. Run migrations and seed data

```bash
python manage.py migrate
python manage.py createsuperuser
python seed_lessons.py          # optional sample data
```

### 4. Start the development server

```bash
python manage.py runserver
```

Visit http://127.0.0.1:8000

## Running Tests

```bash
python manage.py test courses recommender
```

## Project Structure

```
course-recommendation-system/
├── courses/          # Course, Lesson, Quiz, Enrollment models
├── recommender/      # Views, recommendation engine, URLs
├── users/            # User profiles, points, notifications
├── course_recommender/  # Django settings and root URLs
├── templates/        # HTML templates
├── static/           # Static files
├── requirements.txt
└── .env              # Environment variables (never commit this)
```

## Deployment Notes

- Set `DEBUG=False` and `ALLOWED_HOSTS=yourdomain.com` in `.env`
- Switch to PostgreSQL for production
- Run `python manage.py collectstatic`
- Use gunicorn + nginx (or Railway / Render for simple deployment)
- Never commit `.env` to version control — add it to `.gitignore`
