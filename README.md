# TrainForge

A multi-trainer client management web app for personal trainers, built with Django. Trainers manage their own clients, build training plans, schedule sessions and track progress. Admins manage trainers and subscriptions.

## Features
- Role-based accounts (admin and trainer) with Django authentication and **Google sign-in** (django-allauth).
- Clients, training plans and exercises with full create, edit and delete.
- Appointment **calendar** with events loaded as JSON.
- Progress logging with charts per client.
- **AI exercise-plan generator and reviewer** that call an LLM API (key supplied through the environment).
- Data model: Subscription, User, Client, TrainingPlan, Exercise, Appointment, ProgressLog.
- Production setup for Gunicorn, Nginx and WhiteNoise.

## Screenshots
| | |
|---|---|
| ![Landing page](screenshots/01-landing.png) | ![Sign in](screenshots/02-login.png) |
| ![Trainer dashboard](screenshots/03-dashboard.png) | ![Client list](screenshots/04-clients.png) |
| ![Training plans](screenshots/05-training-plans.png) | ![Progress tracking](screenshots/07-progress.png) |

Screenshots show demo data only.

## Tech stack
Python, Django, django-allauth, Bootstrap, JavaScript, WhiteNoise, Gunicorn, Nginx.

## Run it
```bash
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # set SECRET_KEY, and optional Google and LLM keys
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```
Never commit your `.env` file. Deployment helpers are in `deploy.sh`, `gunicorn.service` and `nginx.conf`; replace the placeholders with your own server details.

## Use of AI
Claude (Anthropic) assisted with the HTML mockups and accessibility review, the Django scaffold, and code review and debugging. Schema design, views, routing and security decisions were my own.
