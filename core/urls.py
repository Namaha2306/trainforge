# ============================================================
# TrainForge — App URL Patterns
# ============================================================
# All TrainForge URLs are defined here and included in
# config/urls.py under the root path ''.
# ============================================================

from django.urls import path
from . import views

urlpatterns = [

    # ── PUBLIC PAGES ──────────────────────────────────────────
    path('',        views.landing,  name='landing'),   # landing page
    path('login/',  views.login_view,  name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('register/', views.register_view, name='register'),

    # ── DASHBOARD ─────────────────────────────────────────────
    path('dashboard/', views.dashboard, name='dashboard'),

    # ── CLIENTS (Rubric 2.4) ───────────────────────────────────
    path('clients/',                    views.client_list,   name='client_list'),
    path('clients/new/',                views.client_create, name='client_create'),
    path('clients/<int:pk>/',           views.client_detail, name='client_detail'),
    path('clients/<int:pk>/edit/',      views.client_edit,   name='client_edit'),
    path('clients/<int:pk>/delete/',    views.client_delete, name='client_delete'),

    # ── TRAINING PLANS (Rubric 3.5) ───────────────────────────
    path('clients/<int:client_pk>/plans/',             views.plan_list,   name='plan_list'),
    path('clients/<int:client_pk>/plans/new/',         views.plan_create, name='plan_create'),
    path('plans/<int:pk>/edit/',                       views.plan_edit,   name='plan_edit'),
    path('plans/<int:pk>/delete/',                     views.plan_delete, name='plan_delete'),

    # ── EXERCISES (Rubric 2.5) ────────────────────────────────
    path('plans/<int:plan_pk>/exercises/new/',         views.exercise_create, name='exercise_create'),
    path('exercises/<int:pk>/edit/',                   views.exercise_edit,   name='exercise_edit'),
    path('exercises/<int:pk>/delete/',                 views.exercise_delete, name='exercise_delete'),

    # ── CALENDAR & APPOINTMENTS (Rubric 3.4) ──────────────────
    path('calendar/',                      views.calendar_view,    name='calendar'),
    path('calendar/events/',               views.calendar_events,  name='calendar_events'),  # JSON endpoint for FullCalendar
    path('appointments/new/',              views.appointment_create, name='appointment_create'),
    path('appointments/<int:pk>/edit/',    views.appointment_edit,   name='appointment_edit'),
    path('appointments/<int:pk>/delete/',  views.appointment_delete, name='appointment_delete'),

    # ── PROGRESS TRACKING (Rubric 3.6) ────────────────────────
    path('clients/<int:client_pk>/progress/',          views.progress_view,   name='progress'),
    path('clients/<int:client_pk>/progress/log/',      views.progress_log,    name='progress_log'),
    path('clients/<int:client_pk>/progress/data/',     views.progress_data,   name='progress_data'),  # JSON for Chart.js

    # ── ADVANCED FEATURE — AI PLAN GENERATOR (Rubric 5.1) ────
    path('plans/<int:plan_pk>/ai-generate/',  views.ai_generate, name='ai_generate'),
    path('plans/<int:plan_pk>/ai-review/',    views.ai_review,   name='ai_review'),
]
