from django import forms
from django.contrib import messages
from django.contrib.auth import authenticate, login
from django.contrib.auth.models import User
from django.shortcuts import redirect, render
from django.http import Http404
from django.core.exceptions import ObjectDoesNotExist

from apps.listings.filters import BUDGET_STEPS, CATEGORY_META, public_listings
from .models import Feedback, UserRole


class PersonaLoginForm(forms.Form):
    username = forms.CharField(label='Username', max_length=150, widget=forms.TextInput(attrs={'autocomplete': 'username'}))
    password = forms.CharField(label='Password', widget=forms.PasswordInput(attrs={'autocomplete': 'current-password'}))


class PersonaRegisterForm(forms.Form):
    full_name = forms.CharField(label='Full name', max_length=150, widget=forms.TextInput(attrs={'autocomplete': 'name'}))
    username = forms.CharField(label='Username', max_length=150, widget=forms.TextInput(attrs={'autocomplete': 'username'}))
    email = forms.EmailField(label='Email', widget=forms.EmailInput(attrs={'autocomplete': 'email'}))
    phone = forms.CharField(label='Phone or WhatsApp', required=False, max_length=20, widget=forms.TextInput(attrs={'placeholder': '+255 7XX XXX XXX', 'type': 'tel', 'autocomplete': 'tel'}))
    agency_name = forms.CharField(label='Agency name', required=False, max_length=150, widget=forms.TextInput(attrs={'autocomplete': 'organization'}))
    company_name = forms.CharField(label='Business name', required=False, max_length=150, widget=forms.TextInput(attrs={'autocomplete': 'organization', 'placeholder': 'Hotel, lodge or dealership'}))
    property_type = forms.CharField(label='What are you looking for?', required=False, max_length=120, widget=forms.TextInput(attrs={'placeholder': 'A plot in Dar, a hotel in Zanzibar, a used car…'}))
    password = forms.CharField(label='Password', min_length=8, help_text='At least 8 characters.', widget=forms.PasswordInput(attrs={'autocomplete': 'new-password'}))
    confirm_password = forms.CharField(label='Repeat password', min_length=8, widget=forms.PasswordInput(attrs={'autocomplete': 'new-password'}))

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
        'title': 'Dalalis and agents',
        'nav': 'Dalali',
        'headline': 'Bring your plots and houses to buyers far beyond your street.',
        'subtext': 'List in minutes, get enquiries from locals and visitors, and earn on every deal you close.',
        'highlights': ['List plots, houses and rentals', 'Get WhatsApp and call enquiries', 'Earn on every deal you close'],
        'extra_field': 'agency_name',
        'template': 'main_app/auth_dalali.html',
    },
    'client': {
        'slug': 'client',
        'title': 'Buyers and visitors',
        'nav': 'Buyer or visitor',
        'headline': 'Find plots, stays and cars at the price you can afford.',
        'subtext': 'Sign in to contact sellers, keep track of what you like and get help from the AI dalali.',
        'highlights': ['Contact dalalis and sellers directly', 'Visit before you pay', 'Help in Kiswahili and English'],
        'extra_field': 'property_type',
        'template': 'main_app/auth_client.html',
    },
    'enterprise': {
        'slug': 'enterprise',
        'title': 'Hotels, lodges and car dealers',
        'nav': 'Business',
        'headline': 'Put your rooms and cars in front of every visitor to East Africa.',
        'subtext': 'From a guesthouse to a five-star resort, from one car to a full showroom.',
        'highlights': ['List many rooms or cars under one account', 'Reach local and international guests', 'Premium placement on the homepage'],
        'extra_field': 'company_name',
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

    listings = public_listings()
    categories = []
    for slug, meta in CATEGORY_META.items():
        categories.append({**meta, 'count': listings.filter(category=slug).count(), 'steps': BUDGET_STEPS[slug]})

    return render(request, 'main_app/index.html', {
        'feedback_success': feedback_success,
        'feedback_error': feedback_error,
        'categories': categories,
        'latest': listings.order_by('-created_at')[:6],
        'ladders': BUDGET_STEPS,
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

    my_listings = request.user.listings.order_by('-created_at')
    return render(request, 'main_app/dashboard.html', {
        'config': config,
        'persona': persona,
        'user_role': user_role,
        'listing_count': my_listings.count(),
        'live_count': my_listings.filter(status='available').count(),
        'recent': my_listings[:3],
        'latest': public_listings().order_by('-created_at')[:3],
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
        'personas': PERSONA_CONFIG.values(),
        'active_tab': 'register' if register_form.is_bound else 'login',
        'extra_field': register_form[config['extra_field']],
        'login_form': login_form,
        'register_form': register_form,
        'persona': persona,
    })


def credits(request):
    """Photo credits for the Tanzania background photos (required by their licences)."""
    from .photos import credits as photo_credits
    return render(request, 'main_app/credits.html', {'photos': sorted(photo_credits().values(), key=lambda p: p['place'])})
