from django import forms
from django.contrib import messages
from django.contrib.auth import authenticate, login
from django.contrib.auth.models import User
from django.shortcuts import redirect, render
from django.http import Http404
from django.core.exceptions import ObjectDoesNotExist

from .models import Feedback, UserRole


class PersonaLoginForm(forms.Form):
    username = forms.CharField(label='Username', max_length=150, widget=forms.TextInput(attrs={'placeholder': 'Enter your username'}))
    password = forms.CharField(label='Password', widget=forms.PasswordInput(attrs={'placeholder': 'Enter your password'}))


class PersonaRegisterForm(forms.Form):
    full_name = forms.CharField(label='Full name', max_length=150, widget=forms.TextInput(attrs={'placeholder': 'Your full name'}))
    username = forms.CharField(label='Username', max_length=150, widget=forms.TextInput(attrs={'placeholder': 'Choose a unique username'}))
    email = forms.EmailField(label='Email', widget=forms.EmailInput(attrs={'placeholder': 'you@example.com'}))
    phone = forms.CharField(label='Phone number', required=False, max_length=20, widget=forms.TextInput(attrs={'placeholder': '+255 7XX XXX XXX'}))
    agency_name = forms.CharField(label='Agency name', required=False, max_length=150, widget=forms.TextInput(attrs={'placeholder': 'Agency / brokerage name'}))
    company_name = forms.CharField(label='Company name', required=False, max_length=150, widget=forms.TextInput(attrs={'placeholder': 'Company / organization name'}))
    property_type = forms.CharField(label='Property type', required=False, max_length=120, widget=forms.TextInput(attrs={'placeholder': 'Homes, villas, rentals, hospitality...'}))
    password = forms.CharField(label='Password', min_length=8, widget=forms.PasswordInput(attrs={'placeholder': 'At least 8 characters'}))
    confirm_password = forms.CharField(label='Confirm password', min_length=8, widget=forms.PasswordInput(attrs={'placeholder': 'Repeat password'}))

    def clean_username(self):
        username = self.cleaned_data['username']
        if User.objects.filter(username__iexact=username).exists():
            raise forms.ValidationError('That username is already taken.')
        return username

    def clean_email(self):
        email = self.cleaned_data['email']
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('An account with this email already exists.')
        return email

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        confirm_password = cleaned_data.get('confirm_password')
        if password and confirm_password and password != confirm_password:
            raise forms.ValidationError('The two password fields did not match.')
        return cleaned_data

    def save(self, role):
        user = User.objects.create_user(
            username=self.cleaned_data['username'],
            email=self.cleaned_data['email'],
            password=self.cleaned_data['password'],
        )
        user.first_name = self.cleaned_data['full_name']
        user.save(update_fields=['first_name'])
        UserRole.objects.update_or_create(
            user=user,
            defaults={
                'role': role,
                'phone': self.cleaned_data.get('phone', ''),
                'agency_name': self.cleaned_data.get('agency_name', ''),
                'company_name': self.cleaned_data.get('company_name', ''),
                'property_type': self.cleaned_data.get('property_type', ''),
            },
        )
        return user


PERSONA_CONFIG = {
    'dalali': {
        'slug': 'dalali',
        'title': 'Dalali portal',
        'headline': 'Join the trusted network of Tanzanian real estate leaders.',
        'subtext': 'List properties, manage leads, and coordinate premium deals with AI support.',
        'accent': 'Dalali',
        'image': 'https://images.unsplash.com/photo-1512918728675-ed5a9ecdebfd?auto=format&fit=crop&w=1400&q=80',
        'highlights': ['Instant listing workflows', 'AI-assisted negotiation support', 'Secure client communication'],
        'template': 'main_app/auth_dalali.html',
    },
    'client': {
        'slug': 'client',
        'title': 'Client gateway',
        'headline': 'Need a dalali, a home, or help with a property journey?',
        'subtext': 'Create an account to ask for guidance, book visits, and work with trusted professionals.',
        'accent': 'Client',
        'image': 'https://images.unsplash.com/photo-1502672260266-1c1ef2d93688?auto=format&fit=crop&w=1400&q=80',
        'highlights': ['Request property visits', 'Save preferred listings', 'Coordinate with trusted professionals'],
        'template': 'main_app/auth_client.html',
    },
    'enterprise': {
        'slug': 'enterprise',
        'title': 'Enterprise & hospitality access',
        'headline': 'Bring estates, hotels, accommodations and corporations into the ecosystem.',
        'subtext': 'Onboard your team for listings, multi-property coordination, and premium visibility.',
        'accent': 'Enterprise',
        'image': 'https://images.unsplash.com/photo-1494526585095-c41746248156?auto=format&fit=crop&w=1400&q=80',
        'highlights': ['Multi-property management', 'Corporate onboarding flows', 'Trusted partner access'],
        'template': 'main_app/auth_enterprise.html',
    },
}


def index(request):
    feedback_success = False
    feedback_error = ''

    if request.method == 'POST' and request.POST.get('feedback_message'):
        name = request.POST.get('feedback_name', '').strip()
        email = request.POST.get('feedback_email', '').strip()
        region = request.POST.get('feedback_region', '').strip()
        message = request.POST.get('feedback_message', '').strip()

        if not name or not message:
            feedback_error = 'Please provide your name and feedback message before sending.'
        else:
            Feedback.objects.create(
                name=name,
                email=email,
                region=region,
                message=message,
            )
            feedback_success = True

    return render(request, 'main_app/index.html', {
        'feedback_success': feedback_success,
        'feedback_error': feedback_error,
    })


def get_user_role(user):
    if not user.is_authenticated:
        return None
    try:
        return user.dalali_role
    except ObjectDoesNotExist:
        return None


def dashboard(request, persona):
    config = PERSONA_CONFIG.get(persona)
    if not config:
        raise Http404('This persona portal does not exist.')

    user_role = get_user_role(request.user)
    if not user_role or user_role.role != persona:
        return redirect('main_app:persona_auth', persona=persona)

    return render(request, 'main_app/dashboard.html', {
        'config': config,
        'persona': persona,
        'user_role': user_role,
    })


def persona_auth(request, persona):
    config = PERSONA_CONFIG.get(persona)
    if not config:
        raise Http404('This persona portal does not exist.')

    login_form = PersonaLoginForm()
    register_form = PersonaRegisterForm()

    if request.method == 'POST':
        if request.POST.get('form_type') == 'register':
            register_form = PersonaRegisterForm(request.POST)
            if register_form.is_valid():
                user = register_form.save(role=persona)
                login(request, user)
                messages.success(request, f'Welcome to Dalali Faster, {user.first_name or user.username}.')
                return redirect('main_app:dashboard', persona=persona)
        else:
            login_form = PersonaLoginForm(request.POST)
            if login_form.is_valid():
                username = login_form.cleaned_data['username']
                password = login_form.cleaned_data['password']
                user = authenticate(request, username=username, password=password)
                if user is not None:
                    login(request, user)
                    messages.success(request, 'Signed in successfully.')
                    return redirect('main_app:dashboard', persona=persona)
                login_form.add_error(None, 'These credentials are not valid for this portal.')

    return render(request, config['template'], {
        'config': config,
        'login_form': login_form,
        'register_form': register_form,
        'persona': persona,
    })
