from django import forms
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import Http404
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, TemplateView, UpdateView

from .filters import BUDGET_STEPS, CATEGORY_META, apply_filters, public_listings, read_filters
from .models import Listing


class ListingForm(forms.ModelForm):
    class Meta:
        model = Listing
        fields = ['category', 'title', 'region', 'price', 'status', 'description', 'image_url', 'contact_phone']
        labels = {
            'category': 'What are you listing?',
            'price': 'Price (TSh)',
            'image_url': 'Photo link',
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


    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.instance.pk:
            self.initial['price'] = None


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
        return Listing.objects.filter(owner=self.request.user).order_by('-created_at')


class ListingCreateView(LoginRequiredMixin, CreateView):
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

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        listing = self.object
        context['category'] = CATEGORY_META.get(listing.category)
        context['similar'] = (
            public_listings().filter(category=listing.category).exclude(pk=listing.pk).order_by('-created_at')[:3]
        )
        context['is_owner'] = self.request.user.is_authenticated and listing.owner_id == self.request.user.id
        return context


class ListingUpdateView(LoginRequiredMixin, UpdateView):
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
