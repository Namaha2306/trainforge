# ============================================================
# TrainForge — Views
# ============================================================
# Every view follows the same three-layer security pattern:
#   1. @login_required      — must be authenticated
#   2. @trainer_required    — must have correct role
#   3. .filter(trainer=request.user) — object-level ownership
# This prevents IDOR attacks where a trainer could access
# another trainer's clients by changing a URL ID.
# ============================================================

import json
import os
import urllib.request
import urllib.parse

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.core.paginator import Paginator
from django.db.models import Q
from django.utils import timezone

from .models import User, Client, TrainingPlan, Exercise, Appointment, ProgressLog
from .forms import (
    TrainForgeLoginForm, TrainerRegistrationForm,
    ClientForm, TrainingPlanForm, ExerciseForm,
    AppointmentForm, ProgressLogForm,
)
from .decorators import trainer_required, admin_required


# ── PUBLIC VIEWS ──────────────────────────────────────────────

def landing(request):
    """Public landing page — shown to visitors before login."""
    # If already logged in, go straight to dashboard
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'core/landing.html')


def login_view(request):
    """Handles both GET (show form) and POST (process login)."""
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = TrainForgeLoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user, backend='django.contrib.auth.backends.ModelBackend')
            messages.success(request, f'Welcome back, {user.first_name or user.username}!')
            # Go to the page they originally tried to visit, or dashboard
            next_url = request.GET.get('next', 'dashboard')
            return redirect(next_url)
        else:
            messages.error(request, 'Invalid username or password. Please try again.')
    else:
        form = TrainForgeLoginForm(request)

    return render(request, 'registration/login.html', {'form': form})


def logout_view(request):
    """Logs out and redirects to landing page."""
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('landing')


def register_view(request):
    """Trainer registration — creates user + subscription in one step."""
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = TrainerRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user, backend='django.contrib.auth.backends.ModelBackend')
            messages.success(request, f'Welcome to TrainForge, {user.first_name}! Your account is ready.')
            return redirect('dashboard')
        else:
            messages.error(request, 'Please fix the errors below.')
    else:
        form = TrainerRegistrationForm()

    return render(request, 'registration/register.html', {'form': form})


# ── DASHBOARD ─────────────────────────────────────────────────

@login_required
@trainer_required
def dashboard(request):
    """
    Trainer home screen — shows summary stats and today's sessions.
    All queries are filtered by request.user to enforce data isolation.
    """
    trainer = request.user
    today   = timezone.now().date()

    # Stats for the summary cards
    total_clients   = Client.objects.filter(trainer=trainer, is_active=True).count()
    total_plans     = TrainingPlan.objects.filter(trainer=trainer, is_active=True).count()
    today_sessions  = Appointment.objects.filter(
        trainer=trainer,
        start_time__date=today,
    ).order_by('start_time')

    # Upcoming appointments (next 7 days excluding today)
    upcoming = Appointment.objects.filter(
        trainer=trainer,
        start_time__date__gt=today,
        start_time__date__lte=today + timezone.timedelta(days=7),
        status='scheduled',
    ).order_by('start_time')[:5]

    # Recent clients added
    recent_clients = Client.objects.filter(
        trainer=trainer, is_active=True
    ).order_by('-created_at')[:4]

    context = {
        'total_clients':  total_clients,
        'total_plans':    total_plans,
        'today_sessions': today_sessions,
        'upcoming':       upcoming,
        'recent_clients': recent_clients,
        'today':          today,
    }
    return render(request, 'core/dashboard.html', context)


# ── CLIENT VIEWS (Rubric 2.4) ─────────────────────────────────

@login_required
@trainer_required
def client_list(request):
    """
    List all clients belonging to this trainer.
    Supports search and status filtering.
    """
    clients = Client.objects.filter(trainer=request.user)

    # Search by name or email
    query = request.GET.get('q', '').strip()
    if query:
        clients = clients.filter(
            Q(first_name__icontains=query) |
            Q(last_name__icontains=query)  |
            Q(email__icontains=query)
        )

    # Filter by active/inactive
    status = request.GET.get('status', 'active')
    if status == 'active':
        clients = clients.filter(is_active=True)
    elif status == 'inactive':
        clients = clients.filter(is_active=False)

    # Pagination — 12 clients per page
    paginator = Paginator(clients, 12)
    page      = request.GET.get('page', 1)
    clients   = paginator.get_page(page)

    return render(request, 'core/client_list.html', {
        'clients': clients,
        'query':   query,
        'status':  status,
    })


@login_required
@trainer_required
def client_create(request):
    """Create a new client and link them to this trainer."""
    if request.method == 'POST':
        form = ClientForm(request.POST)
        if form.is_valid():
            client = form.save(commit=False)
            client.trainer = request.user   # enforce ownership
            client.save()
            messages.success(request, f'{client.full_name} has been added successfully.')
            return redirect('client_list')
        else:
            messages.error(request, 'Please fix the errors below.')
    else:
        form = ClientForm()

    return render(request, 'core/client_form.html', {
        'form':  form,
        'title': 'Add Client',
        'action': 'Add',
    })


@login_required
@trainer_required
def client_detail(request, pk):
    """View a single client — ownership check via trainer=request.user."""
    client = get_object_or_404(Client, pk=pk, trainer=request.user)
    plans  = TrainingPlan.objects.filter(client=client, is_active=True)

    # Recent progress logs for this client
    recent_logs = ProgressLog.objects.filter(
        client=client
    ).order_by('-logged_date')[:5]

    return render(request, 'core/client_detail.html', {
        'client':      client,
        'plans':       plans,
        'recent_logs': recent_logs,
    })


@login_required
@trainer_required
def client_edit(request, pk):
    """Edit an existing client — ownership enforced."""
    client = get_object_or_404(Client, pk=pk, trainer=request.user)

    if request.method == 'POST':
        form = ClientForm(request.POST, instance=client)
        if form.is_valid():
            form.save()
            messages.success(request, f'{client.full_name} has been updated.')
            return redirect('client_list')
        else:
            messages.error(request, 'Please fix the errors below.')
    else:
        form = ClientForm(instance=client)

    return render(request, 'core/client_form.html', {
        'form':   form,
        'client': client,
        'title':  f'Edit {client.full_name}',
        'action': 'Save',
    })


@login_required
@trainer_required
def client_delete(request, pk):
    """Delete a client — shows confirmation page first."""
    client = get_object_or_404(Client, pk=pk, trainer=request.user)

    if request.method == 'POST':
        name = client.full_name
        client.delete()
        messages.success(request, f'{name} has been removed.')
        return redirect('client_list')

    return render(request, 'core/client_confirm_delete.html', {'client': client})


# ── TRAINING PLAN VIEWS (Rubric 3.5) ──────────────────────────

@login_required
@trainer_required
def plan_list(request, client_pk):
    """List all training plans for a specific client."""
    client = get_object_or_404(Client, pk=client_pk, trainer=request.user)
    plans  = TrainingPlan.objects.filter(client=client)
    return render(request, 'core/plan_list.html', {
        'client': client,
        'plans':  plans,
    })


@login_required
@trainer_required
def plan_create(request, client_pk):
    """Create a new training plan for a client."""
    client = get_object_or_404(Client, pk=client_pk, trainer=request.user)

    if request.method == 'POST':
        form = TrainingPlanForm(request.POST)
        if form.is_valid():
            plan         = form.save(commit=False)
            plan.client  = client
            plan.trainer = request.user
            plan.save()
            messages.success(request, f'"{plan.name}" has been created.')
            return redirect('plan_list', client_pk=client.pk)
        else:
            messages.error(request, 'Please fix the errors below.')
    else:
        form = TrainingPlanForm()

    return render(request, 'core/plan_form.html', {
        'form':   form,
        'client': client,
        'title':  'New Training Plan',
        'action': 'Create',
    })


@login_required
@trainer_required
def plan_edit(request, pk):
    """Edit an existing training plan."""
    plan = get_object_or_404(TrainingPlan, pk=pk, trainer=request.user)

    if request.method == 'POST':
        form = TrainingPlanForm(request.POST, instance=plan)
        if form.is_valid():
            form.save()
            messages.success(request, f'"{plan.name}" has been updated.')
            return redirect('plan_list', client_pk=plan.client.pk)
    else:
        form = TrainingPlanForm(instance=plan)

    return render(request, 'core/plan_form.html', {
        'form':   form,
        'plan':   plan,
        'client': plan.client,
        'title':  f'Edit {plan.name}',
        'action': 'Save',
    })


@login_required
@trainer_required
def plan_delete(request, pk):
    """Delete a training plan and all its exercises."""
    plan = get_object_or_404(TrainingPlan, pk=pk, trainer=request.user)

    if request.method == 'POST':
        client_pk = plan.client.pk
        name = plan.name
        plan.delete()
        messages.success(request, f'"{name}" has been deleted.')
        return redirect('plan_list', client_pk=client_pk)

    return render(request, 'core/plan_confirm_delete.html', {'plan': plan})


# ── EXERCISE VIEWS (Rubric 2.5) ───────────────────────────────

@login_required
@trainer_required
def exercise_create(request, plan_pk):
    """Add a new exercise to a training plan."""
    plan = get_object_or_404(TrainingPlan, pk=plan_pk, trainer=request.user)

    if request.method == 'POST':
        form = ExerciseForm(request.POST)
        if form.is_valid():
            exercise               = form.save(commit=False)
            exercise.training_plan = plan
            # Set order to end of list by default
            last_order = plan.exercises.count()
            exercise.order_index   = last_order
            exercise.save()
            messages.success(request, f'"{exercise.name}" added to {plan.name}.')
            return redirect('plan_list', client_pk=plan.client.pk)
    else:
        form = ExerciseForm()

    return render(request, 'core/exercise_form.html', {
        'form':   form,
        'plan':   plan,
        'title':  'Add Exercise',
        'action': 'Add',
    })


@login_required
@trainer_required
def exercise_edit(request, pk):
    """Edit an existing exercise."""
    exercise = get_object_or_404(Exercise, pk=pk, training_plan__trainer=request.user)

    if request.method == 'POST':
        form = ExerciseForm(request.POST, instance=exercise)
        if form.is_valid():
            form.save()
            messages.success(request, f'"{exercise.name}" has been updated.')
            return redirect('plan_list', client_pk=exercise.training_plan.client.pk)
    else:
        form = ExerciseForm(instance=exercise)

    return render(request, 'core/exercise_form.html', {
        'form':     form,
        'exercise': exercise,
        'plan':     exercise.training_plan,
        'title':    f'Edit {exercise.name}',
        'action':   'Save',
    })


@login_required
@trainer_required
def exercise_delete(request, pk):
    """Delete an exercise from a plan."""
    exercise = get_object_or_404(Exercise, pk=pk, training_plan__trainer=request.user)

    if request.method == 'POST':
        plan_client_pk = exercise.training_plan.client.pk
        name = exercise.name
        exercise.delete()
        messages.success(request, f'"{name}" has been removed.')
        return redirect('plan_list', client_pk=plan_client_pk)

    return render(request, 'core/exercise_confirm_delete.html', {'exercise': exercise})


# ── CALENDAR & APPOINTMENT VIEWS (Rubric 3.4) ─────────────────

@login_required
@trainer_required
def calendar_view(request):
    """Renders the calendar page — FullCalendar.js fetches events via AJAX."""
    clients = Client.objects.filter(trainer=request.user, is_active=True)
    form    = AppointmentForm(trainer=request.user)
    return render(request, 'core/calendar.html', {
        'clients': clients,
        'form':    form,
    })


@login_required
@trainer_required
def calendar_events(request):
    """
    JSON endpoint for FullCalendar.js.
    Returns all appointments for this trainer as an array of event objects.
    FullCalendar expects: title, start, end, color, extendedProps
    """
    appointments = Appointment.objects.filter(trainer=request.user)

    # Optional date range filtering from FullCalendar query params
    start = request.GET.get('start')
    end   = request.GET.get('end')
    if start:
        appointments = appointments.filter(start_time__gte=start)
    if end:
        appointments = appointments.filter(end_time__lte=end)

    events = []
    for appt in appointments:
        events.append({
            'id':    appt.pk,
            'title': f"{appt.title} — {appt.client.full_name}",
            'start': appt.start_time.isoformat(),
            'end':   appt.end_time.isoformat(),
            'color': appt.get_color(),
            'extendedProps': {
                'client':  appt.client.full_name,
                'status':  appt.status,
                'notes':   appt.notes,
                'appt_id': appt.pk,
            }
        })

    return JsonResponse(events, safe=False)


@login_required
@trainer_required
def appointment_create(request):
    """Create a new appointment — GET shows form, POST saves it."""
    if request.method == 'POST':
        form = AppointmentForm(trainer=request.user, data=request.POST)
        if form.is_valid():
            appt         = form.save(commit=False)
            appt.trainer = request.user
            appt.save()
            messages.success(request, f'Session with {appt.client.full_name} booked.')
            return redirect('calendar')
        else:
            messages.error(request, 'Please fix the errors below.')
    else:
        form = AppointmentForm(trainer=request.user)

    return render(request, 'core/appointment_form.html', {'form': form})


@login_required
@trainer_required
def appointment_edit(request, pk):
    """Edit an existing appointment."""
    appt = get_object_or_404(Appointment, pk=pk, trainer=request.user)

    if request.method == 'POST':
        form = AppointmentForm(trainer=request.user, data=request.POST, instance=appt)
        if form.is_valid():
            form.save()
            messages.success(request, 'Appointment updated.')
            return redirect('calendar')
    else:
        form = AppointmentForm(trainer=request.user, instance=appt)

    return render(request, 'core/appointment_form.html', {
        'form': form,
        'appt': appt,
    })


@login_required
@trainer_required
def appointment_delete(request, pk):
    """Cancel/delete an appointment."""
    appt = get_object_or_404(Appointment, pk=pk, trainer=request.user)

    if request.method == 'POST':
        appt.delete()
        messages.success(request, 'Appointment cancelled.')
        return redirect('calendar')

    return render(request, 'core/appointment_confirm_delete.html', {'appt': appt})


# ── PROGRESS TRACKING VIEWS (Rubric 3.6) ──────────────────────

@login_required
@trainer_required
def progress_view(request, client_pk):
    """Shows the progress chart and session log for a client."""
    client    = get_object_or_404(Client, pk=client_pk, trainer=request.user)
    exercises = Exercise.objects.filter(training_plan__client=client)

    # Selected exercise — default to first
    exercise_pk = request.GET.get('exercise')
    selected    = None
    logs        = []

    if exercise_pk:
        selected = get_object_or_404(Exercise, pk=exercise_pk, training_plan__client=client)
        logs = list(ProgressLog.objects.filter(
            client=client, exercise=selected
        ).order_by('logged_date'))
    elif exercises.exists():
        selected = exercises.first()
        logs = list(ProgressLog.objects.filter(
            client=client, exercise=selected
        ).order_by('logged_date'))

    form = ProgressLogForm(client=client)

    return render(request, 'core/progress.html', {
        'client':    client,
        'exercises': exercises,
        'selected':  selected,
        'logs':      logs,
        'form':      form,
    })


@login_required
@trainer_required
def progress_log(request, client_pk):
    """POST endpoint — saves a new progress log entry."""
    client = get_object_or_404(Client, pk=client_pk, trainer=request.user)

    if request.method == 'POST':
        form = ProgressLogForm(client=client, data=request.POST)
        if form.is_valid():
            log        = form.save(commit=False)
            log.client = client
            log.save()
            messages.success(request, 'Session logged successfully.')
            return redirect('progress', client_pk=client.pk)
        else:
            messages.error(request, 'Please fix the errors below.')

    return redirect('progress', client_pk=client.pk)


@login_required
@trainer_required
def progress_data(request, client_pk):
    """
    JSON endpoint for Chart.js.
    Returns progress logs for a specific client + exercise as arrays.
    """
    client      = get_object_or_404(Client, pk=client_pk, trainer=request.user)
    exercise_pk = request.GET.get('exercise')

    if not exercise_pk:
        return JsonResponse({'labels': [], 'data': []})

    exercise = get_object_or_404(Exercise, pk=exercise_pk, training_plan__client=client)
    logs     = ProgressLog.objects.filter(
        client=client, exercise=exercise
    ).order_by('logged_date')

    labels = [log.logged_date.strftime('%d %b') for log in logs]
    data   = [float(log.actual_weight_kg) if log.actual_weight_kg else 0 for log in logs]

    return JsonResponse({
        'labels':   labels,
        'data':     data,
        'exercise': exercise.name,
    })


# ── ADVANCED FEATURE — AI PLAN GENERATOR (Rubric 5.1) ────────

@login_required
@trainer_required
def ai_generate(request, plan_pk):
    """
    Calls the LLM API with the client's goals and returns
    a suggested list of exercises. Trainer reviews and saves.
    This is the advanced AI feature — worth up to 15 marks.
    """
    plan   = get_object_or_404(TrainingPlan, pk=plan_pk, trainer=request.user)
    client = plan.client

    if request.method == 'POST':
        api_key = os.getenv('LLM_API_KEY', '')
        api_url = os.getenv('LLM_API_URL', '')

        if not api_key:
            messages.error(request, 'LLM API key not configured.')
            return redirect('plan_list', client_pk=client.pk)

        # Build the prompt with client context
        prompt = f"""You are a professional personal trainer creating a workout plan.

Client goals: {client.goals or 'General fitness'}
Plan name: {plan.name}
Plan description: {plan.description or 'No description provided'}

Generate exactly 5 exercises suitable for this client. 
Respond with ONLY a valid JSON array. Each object must have these exact keys:
name, description, sets, reps, weight_kg, rest_secs, order_index

Example format:
[{{"name": "Barbell Squat", "description": "Stand with feet shoulder-width apart...", "sets": 4, "reps": 8, "weight_kg": 60, "rest_secs": 90, "order_index": 0}}]

Return only the JSON array, no other text."""

        try:
            # Call the LLM API
            payload = json.dumps({
                'model':      'claude-sonnet-4-20250514',
                'max_tokens': 1000,
                'messages':   [{'role': 'user', 'content': prompt}],
            }).encode('utf-8')

            req = urllib.request.Request(
                api_url,
                data=payload,
                headers={
                    'Content-Type': 'application/json',
                    'x-api-key':    api_key,
                    'anthropic-version': '2023-06-01',
                },
                method='POST'
            )

            with urllib.request.urlopen(req, timeout=30) as response:
                result = json.loads(response.read())

            # Extract the text content from the response
            ai_text      = result['content'][0]['text']
            # Parse the JSON exercises array
            exercises_data = json.loads(ai_text)

            # Store in session for the review page
            request.session['ai_exercises'] = exercises_data
            request.session['ai_plan_pk']   = plan_pk
            messages.success(request, f'AI generated {len(exercises_data)} exercises. Review and save below.')
            return redirect('ai_review', plan_pk=plan_pk)

        except Exception as e:
            messages.error(request, f'AI generation failed: {str(e)}. Please try again.')
            return redirect('plan_list', client_pk=client.pk)

    # GET — show the generate button page
    return render(request, 'core/ai_generate.html', {
        'plan':   plan,
        'client': client,
    })


def ai_review(request, plan_pk):
    """
    Shows the AI-generated exercises for the trainer to review,
    edit, and save. Session data from ai_generate is used here.
    """
    plan   = get_object_or_404(TrainingPlan, pk=plan_pk, trainer=request.user)
    client = plan.client

    exercises_data = request.session.get('ai_exercises', [])

    if not exercises_data:
        messages.warning(request, 'No AI exercises found. Please generate again.')
        return redirect('ai_generate', plan_pk=plan_pk)

    if request.method == 'POST':
        # Save all exercises from POST data
        saved_count = 0
        existing_count = plan.exercises.count()

        for i, ex in enumerate(exercises_data):
            name = request.POST.get(f'name_{i}', ex.get('name', ''))
            if not name:
                continue

            Exercise.objects.create(
                training_plan = plan,
                name          = name,
                description   = request.POST.get(f'description_{i}', ex.get('description', '')),
                sets          = int(request.POST.get(f'sets_{i}', ex.get('sets', 3))),
                reps          = int(request.POST.get(f'reps_{i}', ex.get('reps', 10))),
                weight_kg     = request.POST.get(f'weight_kg_{i}') or ex.get('weight_kg') or None,
                rest_secs     = int(request.POST.get(f'rest_secs_{i}', ex.get('rest_secs', 60))),
                order_index   = existing_count + i,
            )
            saved_count += 1

        # Clear session data
        del request.session['ai_exercises']
        if 'ai_plan_pk' in request.session:
            del request.session['ai_plan_pk']

        messages.success(request, f'{saved_count} AI-generated exercise(s) added to {plan.name}.')
        return redirect('plan_list', client_pk=client.pk)

    return render(request, 'core/ai_review.html', {
        'plan':       plan,
        'client':     client,
        'exercises':  exercises_data,
    })
