from django import forms
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import ValidationError
from django.db import transaction
from django.http import Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse, reverse_lazy
from django.utils import timezone
from django.views import View
from django.views.decorators.cache import cache_control
from django.utils.decorators import method_decorator
from django.views.generic import CreateView, DeleteView, DetailView, ListView, TemplateView, UpdateView

from .filters import BUDGET_STEPS, CATEGORY_META, apply_filters, public_listings, read_filters, with_photos
from .models import Listing, ListingPhoto, PickupRequest
from .photos import MAX_PHOTOS, to_webp


class MultiplePhotoInput(forms.ClearableFileInput):
    allow_multiple_selected = True


class MultiplePhotoField(forms.FileField):
    widget = MultiplePhotoInput

    def clean(self, data, initial=None):
        files = data if isinstance(data, (list, tuple)) else ([data] if data else [])
        return [super(MultiplePhotoField, self).clean(f, initial) for f in files]


class ListingForm(forms.ModelForm):
    class Meta:
        model = Listing
        fields = ['category', 'title', 'region', 'price', 'status', 'description', 'image_url', 'contact_phone']
        labels = {
            'category': 'What are you listing?',
            'price': 'Price (TSh)',
            'image_url': 'Or a link to a photo',
            'contact_phone': 'Phone or WhatsApp',
        }
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'e.g. Surveyed 30×40 plot, Kigamboni'}),
            'region': forms.TextInput(attrs={'placeholder': 'Dar es Salaam, Arusha, Zanzibar…', 'list': 'df-region-list'}),
            'price': forms.NumberInput(attrs={'placeholder': '15000000', 'min': '0', 'step': '1000', 'inputmode': 'numeric'}),
            'description': forms.Textarea(attrs={'rows': 5, 'placeholder': 'Size, title deed status, rooms, mileage, what makes it worth a visit…'}),
            'image_url': forms.URLInput(attrs={'placeholder': 'https://…'}),
            'contact_phone': forms.TextInput(attrs={'placeholder': '+255 7XX XXX XXX', 'type': 'tel', 'autocomplete': 'tel'}),
        }


    photos = MultiplePhotoField(
        required=False, label='Photos',
        help_text=f'Your own real photos of the plot, room or car. Up to {MAX_PHOTOS}, JPG, PNG or WebP.',
        widget=MultiplePhotoInput(attrs={'accept': 'image/*', 'multiple': True}),
    )
    remove_photos = forms.ModelMultipleChoiceField(
        queryset=ListingPhoto.objects.none(), required=False, widget=forms.CheckboxSelectMultiple,
        label='Remove photos',
    )
    field_order = ['category', 'title', 'region', 'price', 'status', 'description', 'photos', 'remove_photos', 'image_url', 'contact_phone']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.instance.pk:
            self.initial['price'] = None
            del self.fields['remove_photos']
        else:
            existing = self.instance.photos.defer('data')
            if existing:
                self.fields['remove_photos'].queryset = existing.defer('data')
                self.fields['remove_photos'].label_from_instance = lambda photo: f'Photo {photo.position + 1}'
            else:
                del self.fields['remove_photos']

    def clean_photos(self):
        files = self.cleaned_data.get('photos') or []
        kept = self.instance.photos.count() if self.instance.pk else 0
        removing = len(self.data.getlist('remove_photos')) if hasattr(self.data, 'getlist') else 0
        if kept - removing + len(files) > MAX_PHOTOS:
            raise ValidationError(f'A listing can have up to {MAX_PHOTOS} photos.')
        processed = []
        for upload in files:
            processed.append(to_webp(upload))
        return processed

    def save_photos(self, listing):
        for photo in self.cleaned_data.get('remove_photos') or []:
            photo.delete()
        start = listing.photos.count()
        for i, (data, width, height) in enumerate(self.cleaned_data.get('photos') or []):
            ListingPhoto.objects.create(listing=listing, data=data, width=width, height=height, position=start + i)


class PhotoFormMixin:
    """Save uploaded photos together with the listing."""

    def form_valid(self, form):
        with transaction.atomic():
            response = super().form_valid(form)
            form.save_photos(self.object)
        return response


class PickupForm(forms.ModelForm):
    class Meta:
        model = PickupRequest
        fields = ['name', 'phone', 'pickup_place', 'pickup_time', 'passengers', 'note']
        labels = {
            'name': 'Your name',
            'phone': 'Phone or WhatsApp',
            'pickup_place': 'Pick me up at',
            'pickup_time': 'Date and time',
            'passengers': 'People',
            'note': 'Anything the driver should know?',
        }
        widgets = {
            'name': forms.TextInput(attrs={'autocomplete': 'name'}),
            'phone': forms.TextInput(attrs={'type': 'tel', 'autocomplete': 'tel', 'placeholder': '+255 7XX XXX XXX'}),
            'pickup_place': forms.TextInput(attrs={'placeholder': 'Hotel, airport, bus stand or street'}),
            'pickup_time': forms.DateTimeInput(attrs={'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'),
            'passengers': forms.NumberInput(attrs={'min': 1, 'max': 12}),
            'note': forms.Textarea(attrs={'rows': 2, 'placeholder': 'Flight number, luggage, a landmark…'}),
        }

    def clean_pickup_time(self):
        when = self.cleaned_data['pickup_time']
        if when < timezone.now():
            raise ValidationError('Pick a time in the future.')
        return when

    def clean_passengers(self):
        count = self.cleaned_data['passengers']
        if not 1 <= count <= 12:
            raise ValidationError('Between 1 and 12 people.')
        return count


class BrowseMixin:
    """Category + budget + region + text filtering shared by browse, search and category pages."""
    model = Listing
    context_object_name = 'listings'
    paginate_by = 12
    template_name = 'listings/browse.html'
    fixed_category = None

    def get_filters(self):
        if not hasattr(self, '_filters'):
            self._filters = read_filters(self.request.GET, self.fixed_category)
        return self._filters

    def get_queryset(self):
        return apply_filters(public_listings(), self.get_filters()).order_by('-created_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        filters = self.get_filters()
        params = self.request.GET.copy()
        params.pop('page', None)
        context.update({
            'filters': filters,
            'active_category': CATEGORY_META.get(filters['category']),
            'budget_steps': BUDGET_STEPS.get(filters['category'], []),
            'result_count': context['paginator'].count if context.get('paginator') else len(context['listings']),
            'querystring': params.urlencode(),
            'query': filters['q'],
        })
        return context


class HomeView(BrowseMixin, ListView):
    pass


class UdalaliSearchView(BrowseMixin, ListView):
    pass


class CategoryBrowseView(BrowseMixin, ListView):
    def dispatch(self, request, *args, **kwargs):
        if kwargs['category'] not in CATEGORY_META:
            raise Http404('Unknown category')
        self.fixed_category = kwargs['category']
        return super().dispatch(request, *args, **kwargs)


class MyListingsView(LoginRequiredMixin, ListView):
    model = Listing
    template_name = 'listings/my_listings.html'
    context_object_name = 'listings'

    def get_queryset(self):
        return with_photos(Listing.objects.filter(owner=self.request.user)).order_by('-created_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['pickups'] = (
            PickupRequest.objects.filter(listing__owner=self.request.user).select_related('listing')[:30]
        )
        return context


class ListingCreateView(LoginRequiredMixin, PhotoFormMixin, CreateView):
    model = Listing
    form_class = ListingForm
    template_name = 'listings/listing_form.html'
    success_url = reverse_lazy('listings:mine')

    def get_initial(self):
        initial = super().get_initial()
        if self.request.GET.get('category') in CATEGORY_META:
            initial['category'] = self.request.GET['category']
        role = getattr(self.request.user, 'dalali_role', None)
        if role and role.phone:
            initial['contact_phone'] = role.phone
        return initial

    def form_valid(self, form):
        form.instance.owner = self.request.user
        return super().form_valid(form)


class ListingDetailView(DetailView):
    model = Listing
    template_name = 'listings/listing_detail.html'
    context_object_name = 'listing'

    def get_queryset(self):
        return with_photos(Listing.objects.select_related('owner'))

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        listing = self.object
        context['category'] = CATEGORY_META.get(listing.category)
        context['similar'] = (
            public_listings().filter(category=listing.category).exclude(pk=listing.pk).order_by('-created_at')[:3]
        )
        context['is_owner'] = self.request.user.is_authenticated and listing.owner_id == self.request.user.id
        if 'pickup_form' not in context:
            initial = {'passengers': 1}
            user = self.request.user
            if user.is_authenticated:
                initial['name'] = user.get_full_name() or user.username
                role = getattr(user, 'dalali_role', None)
                if role and role.phone:
                    initial['phone'] = role.phone
            context['pickup_form'] = PickupForm(initial=initial)
        return context


class PickupRequestView(View):
    """Save a ride request for a listing, then show the listing again."""

    def post(self, request, pk):
        listing = get_object_or_404(public_listings(), pk=pk)
        form = PickupForm(request.POST)
        if form.is_valid():
            pickup = form.save(commit=False)
            pickup.listing = listing
            if request.user.is_authenticated:
                pickup.requested_by = request.user
            pickup.save()
            messages.success(request, 'Pickup requested. The dalali will call you to confirm the ride.')
            return redirect(reverse('listings:detail', args=[listing.pk]) + '#getting-there')
        view = ListingDetailView()
        view.setup(request, pk=pk)
        view.object = listing
        context = view.get_context_data(object=listing, pickup_form=form)
        from django.shortcuts import render
        return render(request, view.template_name, context, status=400)


@method_decorator(cache_control(public=True, max_age=60 * 60 * 24 * 30, immutable=True), name='get')
class ListingPhotoView(View):
    def get(self, request, pk):
        photo = get_object_or_404(ListingPhoto.objects.exclude(listing__status='draft'), pk=pk)
        return HttpResponse(bytes(photo.data), content_type='image/webp')


class ListingUpdateView(LoginRequiredMixin, PhotoFormMixin, UpdateView):
    model = Listing
    form_class = ListingForm
    template_name = 'listings/listing_form.html'
    success_url = reverse_lazy('listings:mine')

    def get_queryset(self):
        return self.model.objects.filter(owner=self.request.user)


class ListingDeleteView(LoginRequiredMixin, DeleteView):
    model = Listing
    template_name = 'listings/listing_confirm_delete.html'
    success_url = reverse_lazy('listings:mine')

    def get_queryset(self):
        return self.model.objects.filter(owner=self.request.user)


class MyFavoritesView(TemplateView):
    template_name = 'listings/favorites.html'


class ToggleFavoriteView(TemplateView):
    pass


class SendInquiryView(TemplateView):
    pass


class MapView(TemplateView):
    template_name = 'listings/map.html'
