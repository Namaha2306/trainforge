# ============================================================
# TrainForge — Django Admin Configuration
# ============================================================
# The admin panel handles subscription management (Rubric 2.3)
# Archive is implemented as a custom action — delete is disabled.
# ============================================================

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.utils.html import format_html
from .models import Subscription, User, Client, TrainingPlan, Exercise, Appointment, ProgressLog


# ── SUBSCRIPTION ADMIN ────────────────────────────────────────
# Rubric 2.3 — create, list, edit, archive SaaS subscriptions
@admin.register(Subscription)
class SubscriptionAdmin(admin.ModelAdmin):

    # Columns shown in the list view
    list_display   = ['name', 'plan_tier', 'status_badge', 'user_count', 'created_at']
    list_filter    = ['status', 'plan_tier']           # sidebar filters
    search_fields  = ['name']                          # search bar
    list_per_page  = 10                               # pagination (Rubric 2.3)
    readonly_fields = ['created_at', 'updated_at']

    # Fields shown in the edit form
    fieldsets = [
        ('Subscription Details', {
            'fields': ['name', 'plan_tier', 'status']
        }),
        ('Timestamps', {
            'fields': ['created_at', 'updated_at'],
            'classes': ['collapse'],
        }),
    ]

    # Custom action — archive instead of delete (Rubric 2.3)
    actions = ['archive_subscriptions', 'activate_subscriptions']

    @admin.action(description='Archive selected subscriptions')
    def archive_subscriptions(self, request, queryset):
        """Sets status to archived — preserves all data."""
        count = queryset.update(status='archived')
        self.message_user(request, f'{count} subscription(s) archived successfully.')

    @admin.action(description='Activate selected subscriptions')
    def activate_subscriptions(self, request, queryset):
        count = queryset.update(status='active')
        self.message_user(request, f'{count} subscription(s) activated.')

    # CRITICAL — disable delete entirely as per rubric requirement
    def has_delete_permission(self, request, obj=None):
        return False

    # Custom column showing status as a coloured badge
    @admin.display(description='Status')
    def status_badge(self, obj):
        colours = {'active': 'green', 'archived': 'gray'}
        colour  = colours.get(obj.status, 'gray')
        return format_html(
            '<span style="color:{}; font-weight:600;">{}</span>',
            colour, obj.get_status_display()
        )

    @admin.display(description='Users')
    def user_count(self, obj):
        return obj.users.count()


# ── USER ADMIN ────────────────────────────────────────────────
@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display  = ['username', 'email', 'get_full_name', 'role', 'subscription', 'is_active']
    list_filter   = ['role', 'is_active', 'subscription']
    search_fields = ['username', 'email', 'first_name', 'last_name']
    list_per_page = 20

    # Add role and subscription fields to the user edit form
    fieldsets = UserAdmin.fieldsets + (
        ('TrainForge', {
            'fields': ['role', 'subscription'],
        }),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('TrainForge', {
            'fields': ['role', 'subscription'],
        }),
    )


# ── CLIENT ADMIN ──────────────────────────────────────────────
@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display  = ['full_name', 'trainer', 'email', 'is_active', 'created_at']
    list_filter   = ['is_active', 'trainer']
    search_fields = ['first_name', 'last_name', 'email']
    list_per_page = 20


# ── TRAINING PLAN ADMIN ───────────────────────────────────────
@admin.register(TrainingPlan)
class TrainingPlanAdmin(admin.ModelAdmin):
    list_display  = ['name', 'client', 'trainer', 'is_active', 'start_date', 'end_date']
    list_filter   = ['is_active', 'trainer']
    search_fields = ['name', 'client__first_name', 'client__last_name']
    list_per_page = 20


# ── EXERCISE ADMIN ────────────────────────────────────────────
@admin.register(Exercise)
class ExerciseAdmin(admin.ModelAdmin):
    list_display  = ['name', 'training_plan', 'sets', 'reps', 'weight_kg', 'order_index']
    list_filter   = ['training_plan__trainer']
    search_fields = ['name', 'training_plan__name']
    list_per_page = 20


# ── APPOINTMENT ADMIN ─────────────────────────────────────────
@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display  = ['title', 'client', 'trainer', 'start_time', 'status']
    list_filter   = ['status', 'trainer']
    search_fields = ['title', 'client__first_name', 'client__last_name']
    list_per_page = 20


# ── PROGRESS LOG ADMIN ────────────────────────────────────────
@admin.register(ProgressLog)
class ProgressLogAdmin(admin.ModelAdmin):
    list_display  = ['client', 'exercise', 'logged_date', 'actual_weight_kg', 'actual_reps']
    list_filter   = ['client__trainer']
    search_fields = ['client__first_name', 'exercise__name']
    list_per_page = 20
