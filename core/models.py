# ============================================================
# TrainForge — Database Models
# ============================================================
# All 7 tables from our DBML schema are defined here.
# Each model maps directly to a database table.
# The relationships match our ERD exactly.
# ============================================================

from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone


# ── 1. SUBSCRIPTION ───────────────────────────────────────────
# Top of the multi-tenant hierarchy.
# One row = one gym or business using TrainForge.
# All users, clients, and data are scoped to a subscription.
class Subscription(models.Model):

    PLAN_CHOICES = [
        ('free',       'Free'),
        ('pro',        'Pro'),
        ('enterprise', 'Enterprise'),
    ]

    STATUS_CHOICES = [
        ('active',   'Active'),
        ('archived', 'Archived'),   # archive instead of delete (Rubric 2.3)
    ]

    name      = models.CharField(max_length=200)                          # gym name
    plan_tier = models.CharField(max_length=20, choices=PLAN_CHOICES, default='free')
    status    = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} ({self.get_plan_tier_display()})"

    def is_active(self):
        return self.status == 'active'


# ── 2. USER ───────────────────────────────────────────────────
# Extends Django's built-in AbstractUser to add role and subscription.
# Only admins and trainers log in — clients do NOT have accounts.
# AUTH_USER_MODEL = 'core.User' is set in settings.py
class User(AbstractUser):

    ROLE_CHOICES = [
        ('admin',   'Admin'),
        ('trainer', 'Trainer'),
    ]

    # Which gym this user belongs to — isolates data between gyms
    subscription = models.ForeignKey(
        Subscription,
        on_delete=models.PROTECT,  # can't delete a subscription that has users
        null=True, blank=True,
        related_name='users'
    )

    # Single role column — simpler than a junction table for this use case
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='trainer')

    class Meta:
        ordering = ['last_name', 'first_name']

    def __str__(self):
        return f"{self.get_full_name()} ({self.role})"

    def is_trainer(self):
        return self.role == 'trainer'

    def is_admin(self):
        return self.role == 'admin'


# ── 3. CLIENT ─────────────────────────────────────────────────
# Client profiles managed by trainers.
# Clients don't log in — they are managed on behalf of by their trainer.
# This separation keeps fitness-specific fields out of the user table.
class Client(models.Model):

    # The trainer who manages this client
    trainer = models.ForeignKey(
        User,
        on_delete=models.PROTECT,   # don't delete clients if trainer is removed
        related_name='clients'
    )

    # Personal details
    first_name    = models.CharField(max_length=100)
    last_name     = models.CharField(max_length=100)
    email         = models.EmailField(blank=True)
    phone         = models.CharField(max_length=20, blank=True)
    date_of_birth = models.DateField(null=True, blank=True)

    # Fitness information
    goals                = models.TextField(blank=True)  # client's fitness goals
    preferred_appt_days  = models.CharField(max_length=100, blank=True)  # e.g. "Mon,Wed,Fri"
    preferred_appt_time  = models.TimeField(null=True, blank=True)       # preferred session time
    notes                = models.TextField(blank=True)  # trainer notes

    # Soft delete — archive instead of destroy
    is_active  = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['last_name', 'first_name']

    def __str__(self):
        return f"{self.first_name} {self.last_name}"

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"

    @property
    def initials(self):
        return f"{self.first_name[0]}{self.last_name[0]}".upper()


# ── 4. TRAINING PLAN ──────────────────────────────────────────
# A named workout program assigned to one client by one trainer.
# One client can have multiple plans (strength + cardio simultaneously).
class TrainingPlan(models.Model):

    # Which client this plan belongs to
    client  = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='plans')
    # Which trainer created it (for auth checks)
    trainer = models.ForeignKey(User, on_delete=models.PROTECT, related_name='plans')

    name        = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    start_date  = models.DateField(null=True, blank=True)
    end_date    = models.DateField(null=True, blank=True)
    is_active   = models.BooleanField(default=True)
    created_at  = models.DateTimeField(auto_now_add=True)
    updated_at  = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} — {self.client}"


# ── 5. EXERCISE ───────────────────────────────────────────────
# An individual movement within a training plan.
# order_index controls the display sequence so trainers
# can arrange exercises in a logical workout order.
class Exercise(models.Model):

    # Which plan this exercise belongs to (NOT NULL — must have a plan)
    training_plan = models.ForeignKey(
        TrainingPlan,
        on_delete=models.CASCADE,   # delete exercises when plan is deleted
        related_name='exercises'
    )

    name         = models.CharField(max_length=200)
    description  = models.TextField(blank=True)       # coaching cues
    sets         = models.PositiveIntegerField(default=3)
    reps         = models.PositiveIntegerField(default=10)
    weight_kg    = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    duration_secs = models.PositiveIntegerField(null=True, blank=True)  # for timed exercises
    rest_secs    = models.PositiveIntegerField(null=True, blank=True)   # rest between sets
    order_index  = models.PositiveIntegerField(default=0)               # display order
    created_at   = models.DateTimeField(auto_now_add=True)
    updated_at   = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['order_index']

    def __str__(self):
        return f"{self.name} ({self.sets}×{self.reps})"


# ── 6. APPOINTMENT ────────────────────────────────────────────
# A scheduled session between a trainer and a client.
# The start_time and end_time fields feed directly into
# FullCalendar.js as the 'start' and 'end' event properties.
class Appointment(models.Model):

    STATUS_CHOICES = [
        ('scheduled',  'Scheduled'),
        ('completed',  'Completed'),
        ('cancelled',  'Cancelled'),
        ('pending',    'Pending'),
    ]

    # Who runs the session and who attends
    trainer = models.ForeignKey(User, on_delete=models.PROTECT, related_name='appointments')
    client  = models.ForeignKey(Client, on_delete=models.PROTECT, related_name='appointments')

    title      = models.CharField(max_length=200)    # shown on calendar event
    start_time = models.DateTimeField()              # maps to FullCalendar 'start'
    end_time   = models.DateTimeField()              # maps to FullCalendar 'end'
    status     = models.CharField(max_length=20, choices=STATUS_CHOICES, default='scheduled')
    notes      = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['start_time']

    def __str__(self):
        return f"{self.title} — {self.client} ({self.start_time.strftime('%d %b %Y %H:%M')})"

    def get_color(self):
        """Returns the FullCalendar event colour based on status."""
        colors = {
            'scheduled': '#2D7A52',   # forest green
            'completed': '#1A5FA8',   # blue
            'cancelled': '#C0392B',   # red
            'pending':   '#C8960A',   # amber
        }
        return colors.get(self.status, '#6B6560')


# ── 7. PROGRESS LOG ───────────────────────────────────────────
# Records actual performance per exercise per session.
# Three FKs: who performed it, what exercise, which appointment.
# Querying by client + exercise + date gives us the chart data.
class ProgressLog(models.Model):

    # The three foreign keys that make this table powerful
    client      = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='progress_logs')
    exercise    = models.ForeignKey(Exercise, on_delete=models.PROTECT, related_name='progress_logs')
    appointment = models.ForeignKey(
        Appointment,
        on_delete=models.SET_NULL,  # log survives if appointment is deleted
        null=True, blank=True,
        related_name='progress_logs'
    )

    logged_date      = models.DateField(default=timezone.now)  # x-axis of chart
    actual_sets      = models.PositiveIntegerField(null=True, blank=True)
    actual_reps      = models.PositiveIntegerField(null=True, blank=True)
    actual_weight_kg = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    duration_secs    = models.PositiveIntegerField(null=True, blank=True)
    notes            = models.TextField(blank=True)
    created_at       = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['logged_date']

    def __str__(self):
        return f"{self.client} — {self.exercise.name} on {self.logged_date}"
