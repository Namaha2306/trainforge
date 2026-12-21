# ============================================================
# TrainForge — Django Forms
# ============================================================
# All forms are ModelForms so validation is tied
# directly to the model field definitions.
# Each form maps to one model and covers all required fields.
# ============================================================

from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from .models import User, Subscription, Client, TrainingPlan, Exercise, Appointment, ProgressLog


# ── AUTH FORMS ────────────────────────────────────────────────

class TrainForgeLoginForm(AuthenticationForm):
    """
    Extends Django's built-in login form.
    Adds CSS classes so the template can style the fields.
    """
    username = forms.CharField(
        widget=forms.TextInput(attrs={
            'class':       'field-input',
            'placeholder': 'Username',
            'autocomplete': 'username',
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class':       'field-input',
            'placeholder': 'Password',
            'autocomplete': 'current-password',
        })
    )


class TrainerRegistrationForm(UserCreationForm):
    """
    Registration form for new trainer accounts.
    Creates a User with role='trainer' and a new Subscription.
    """
    first_name        = forms.CharField(max_length=100, widget=forms.TextInput(attrs={'class': 'field-input', 'autocomplete': 'given-name'}))
    last_name         = forms.CharField(max_length=100, widget=forms.TextInput(attrs={'class': 'field-input', 'autocomplete': 'family-name'}))
    email             = forms.EmailField(widget=forms.EmailInput(attrs={'class': 'field-input', 'autocomplete': 'email'}))
    gym_name          = forms.CharField(max_length=200, label='Gym or Business Name', widget=forms.TextInput(attrs={'class': 'field-input', 'autocomplete': 'organization'}))

    class Meta:
        model  = User
        fields = ['username', 'first_name', 'last_name', 'email', 'gym_name', 'password1', 'password2']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Add CSS class to all fields
        for field in self.fields.values():
            field.widget.attrs.setdefault('class', 'field-input')

    def save(self, commit=True):
        """
        Override save to:
        1. Create a Subscription for the new gym
        2. Assign role='trainer' to the new user
        3. Link user to the subscription
        """
        user = super().save(commit=False)
        user.first_name = self.cleaned_data['first_name']
        user.last_name  = self.cleaned_data['last_name']
        user.email      = self.cleaned_data['email']
        user.role       = 'trainer'

        if commit:
            # Create subscription first
            subscription = Subscription.objects.create(
                name=self.cleaned_data['gym_name'],
                plan_tier='free',
                status='active',
            )
            user.subscription = subscription
            user.save()
        return user


# ── CLIENT FORM ───────────────────────────────────────────────

class ClientForm(forms.ModelForm):
    """
    Form for creating and editing PT clients (Rubric 2.4).
    Covers every field in the Client model.
    """
    class Meta:
        model  = Client
        fields = [
            'first_name', 'last_name', 'email', 'phone',
            'date_of_birth', 'goals', 'preferred_appt_days',
            'preferred_appt_time', 'notes', 'is_active',
        ]
        widgets = {
            'first_name':          forms.TextInput(attrs={'class': 'field-input', 'autocomplete': 'given-name'}),
            'last_name':           forms.TextInput(attrs={'class': 'field-input', 'autocomplete': 'family-name'}),
            'email':               forms.EmailInput(attrs={'class': 'field-input', 'autocomplete': 'email'}),
            'phone':               forms.TextInput(attrs={'class': 'field-input', 'autocomplete': 'tel'}),
            'date_of_birth':       forms.DateInput(attrs={'class': 'field-input', 'type': 'date'}),
            'goals':               forms.Textarea(attrs={'class': 'field-input', 'rows': 3, 'placeholder': 'e.g. Lose 5kg, build upper body strength...'}),
            'preferred_appt_days': forms.TextInput(attrs={'class': 'field-input', 'placeholder': 'e.g. Monday, Wednesday, Friday'}),
            'preferred_appt_time': forms.TimeInput(attrs={'class': 'field-input', 'type': 'time'}),
            'notes':               forms.Textarea(attrs={'class': 'field-input', 'rows': 3, 'placeholder': 'Any additional notes...'}),
            'is_active':           forms.CheckboxInput(attrs={'class': 'field-checkbox'}),
        }


# ── TRAINING PLAN FORM ────────────────────────────────────────

class TrainingPlanForm(forms.ModelForm):
    """Form for creating and editing training plans (Rubric 3.5)."""
    class Meta:
        model  = TrainingPlan
        fields = ['name', 'description', 'start_date', 'end_date', 'is_active']
        widgets = {
            'name':        forms.TextInput(attrs={'class': 'field-input', 'placeholder': 'e.g. 12-Week Strength Program'}),
            'description': forms.Textarea(attrs={'class': 'field-input', 'rows': 3}),
            'start_date':  forms.DateInput(attrs={'class': 'field-input', 'type': 'date'}),
            'end_date':    forms.DateInput(attrs={'class': 'field-input', 'type': 'date'}),
            'is_active':   forms.CheckboxInput(attrs={'class': 'field-checkbox'}),
        }


# ── EXERCISE FORM ─────────────────────────────────────────────

class ExerciseForm(forms.ModelForm):
    """
    Form for adding and editing exercises within a plan (Rubric 2.5).
    Covers all fields: name, description, sets, reps, weight, rest, order.
    """
    class Meta:
        model  = Exercise
        fields = ['name', 'description', 'sets', 'reps', 'weight_kg', 'duration_secs', 'rest_secs', 'order_index']
        widgets = {
            'name':          forms.TextInput(attrs={'class': 'field-input', 'placeholder': 'e.g. Barbell Squat'}),
            'description':   forms.Textarea(attrs={'class': 'field-input', 'rows': 3, 'placeholder': 'Coaching cues and form notes...'}),
            'sets':          forms.NumberInput(attrs={'class': 'field-input', 'min': 1, 'max': 20}),
            'reps':          forms.NumberInput(attrs={'class': 'field-input', 'min': 1, 'max': 200}),
            'weight_kg':     forms.NumberInput(attrs={'class': 'field-input', 'min': 0, 'step': '2.5', 'placeholder': '0 for bodyweight'}),
            'duration_secs': forms.NumberInput(attrs={'class': 'field-input', 'min': 0, 'placeholder': 'seconds (for timed exercises)'}),
            'rest_secs':     forms.NumberInput(attrs={'class': 'field-input', 'min': 0, 'placeholder': 'seconds'}),
            'order_index':   forms.NumberInput(attrs={'class': 'field-input', 'min': 0}),
        }


# ── APPOINTMENT FORM ──────────────────────────────────────────

class AppointmentForm(forms.ModelForm):
    """Form for booking appointments (Rubric 3.4)."""
    class Meta:
        model  = Appointment
        fields = ['client', 'title', 'start_time', 'end_time', 'status', 'notes']
        widgets = {
            'client':     forms.Select(attrs={'class': 'field-input'}),
            'title':      forms.TextInput(attrs={'class': 'field-input', 'placeholder': 'e.g. Leg Day, Upper Body...'}),
            'start_time': forms.DateTimeInput(attrs={'class': 'field-input', 'type': 'datetime-local'}),
            'end_time':   forms.DateTimeInput(attrs={'class': 'field-input', 'type': 'datetime-local'}),
            'status':     forms.Select(attrs={'class': 'field-input'}),
            'notes':      forms.Textarea(attrs={'class': 'field-input', 'rows': 2}),
        }

    def __init__(self, trainer, *args, **kwargs):
        """
        Filter the client dropdown to only show THIS trainer's clients.
        This is object-level security — trainers can't book sessions
        for another trainer's clients.
        """
        super().__init__(*args, **kwargs)
        self.fields['client'].queryset = Client.objects.filter(
            trainer=trainer, is_active=True
        )


# ── PROGRESS LOG FORM ─────────────────────────────────────────

class ProgressLogForm(forms.ModelForm):
    """Form for logging session results (Rubric 3.6)."""
    class Meta:
        model  = ProgressLog
        fields = ['exercise', 'appointment', 'logged_date', 'actual_sets', 'actual_reps', 'actual_weight_kg', 'duration_secs', 'notes']
        widgets = {
            'exercise':          forms.Select(attrs={'class': 'field-input'}),
            'appointment':       forms.Select(attrs={'class': 'field-input'}),
            'logged_date':       forms.DateInput(attrs={'class': 'field-input', 'type': 'date'}),
            'actual_sets':       forms.NumberInput(attrs={'class': 'field-input', 'min': 0}),
            'actual_reps':       forms.NumberInput(attrs={'class': 'field-input', 'min': 0}),
            'actual_weight_kg':  forms.NumberInput(attrs={'class': 'field-input', 'min': 0, 'step': '2.5'}),
            'duration_secs':     forms.NumberInput(attrs={'class': 'field-input', 'min': 0}),
            'notes':             forms.Textarea(attrs={'class': 'field-input', 'rows': 2, 'placeholder': 'How did the session feel?'}),
        }

    def __init__(self, client, *args, **kwargs):
        """Filter exercises and appointments to this client only."""
        super().__init__(*args, **kwargs)
        # Only show exercises from this client's plans
        self.fields['exercise'].queryset = Exercise.objects.filter(
            training_plan__client=client
        )
        # Only show this client's appointments
        self.fields['appointment'].queryset = Appointment.objects.filter(
            client=client
        ).order_by('-start_time')
        self.fields['appointment'].required = False
