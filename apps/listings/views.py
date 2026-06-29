from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, TemplateView, UpdateView

from .models import Listing


class HomeView(ListView):
    model = Listing
    template_name = 'listings/home.html'
    context_object_name = 'listings'
    paginate_by = 12
    ordering = ['-created_at']

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update({
            'total_listings': self.model.objects.count(),
            'available_listings': self.model.objects.filter(status='available').count(),
            'managed_listings': self.model.objects.filter(owner=self.request.user).count() if self.request.user.is_authenticated else 0,
        })
        return context


class UdalaliSearchView(ListView):
    model = Listing
    template_name = 'listings/search.html'
    context_object_name = 'listings'
    paginate_by = 12

    def get_queryset(self):
        query = self.request.GET.get('q', '').strip()
        listings = self.model.objects.filter(status='available')
        if query:
            listings = listings.filter(
                Q(title__icontains=query)
                | Q(description__icontains=query)
                | Q(region__icontains=query)
            )
        return listings.order_by('-created_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['query'] = self.request.GET.get('q', '').strip()
        context['result_count'] = self.get_queryset().count()
        return context


class ListingCreateView(LoginRequiredMixin, CreateView):
    model = Listing
    template_name = 'listings/listing_form.html'
    fields = ['title', 'description', 'region', 'price', 'status']
    success_url = reverse_lazy('listings:home')

    def form_valid(self, form):
        form.instance.owner = self.request.user
        return super().form_valid(form)


class ListingDetailView(DetailView):
    model = Listing
    template_name = 'listings/listing_detail.html'
    context_object_name = 'listing'


class ListingUpdateView(LoginRequiredMixin, UpdateView):
    model = Listing
    template_name = 'listings/listing_form.html'
    fields = ['title', 'description', 'region', 'price', 'status']
    success_url = reverse_lazy('listings:home')

    def get_queryset(self):
        return self.model.objects.filter(owner=self.request.user)


class ListingDeleteView(LoginRequiredMixin, DeleteView):
    model = Listing
    template_name = 'listings/listing_confirm_delete.html'
    success_url = reverse_lazy('listings:home')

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


class CategoryBrowseView(TemplateView):
    template_name = 'listings/category.html'
