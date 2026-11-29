from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import Q
from django.views.generic import DetailView, ListView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy, reverse

from .forms import ProductForm, ProductModeratorForm
from .models import Contact, Product
from .service import get_products_from_cache


class ProductListView(ListView):
    model = Product

    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user
        if user.is_authenticated and user.has_perm("catalog.can_unpublish_product"):
            return queryset
        if not user.is_authenticated:
            return queryset.filter(is_published=True)
        return queryset.filter(Q(is_published=True) | Q(owner=user))


class ProductDetailView(LoginRequiredMixin, DetailView):
    model = Product

    def get_queryset(self):
        return get_products_from_cache()

class ProductCreateView(LoginRequiredMixin, CreateView):
    model = Product
    form_class = ProductForm
    template_name = "catalog/product_create.html"
    success_url = reverse_lazy("catalog:products_list")


    def form_valid(self, form):
        product = form.save()
        user = self.request.user
        product.owner = user
        product.save()
        return super().form_valid(form)

class ProductUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Product
    form_class = ProductForm
    template_name = "catalog/product_update.html"
    success_url = reverse_lazy("catalog:products_list")

    def get_success_url(self):
        return reverse("catalog:product_detail", kwargs={"pk": self.object.pk})

    def test_func(self):
        product = self.get_object()
        user = self.request.user
        return user == product.owner or user.has_perm("catalog.can_unpublish_product")

    # def get_form_class(self):
    #     # user = self.request.user
    #     # if user == self.object.owner:
    #     #     return ProductModeratorForm
    #     # if user.has_perm("catalog.can_unpublish_product"):
    #     #     return ProductModeratorForm
    #     return ProductModeratorForm

    def get_form_class(self):
        user = self.request.user
        if user == self.object.owner:
            return ProductForm
        return ProductModeratorForm

class ProductDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Product
    template_name = "catalog/product_confirm_delete.html"
    success_url = reverse_lazy("catalog:products_list")

    def test_func(self):
        """если True разрешает удаление владельцу или модератору"""
        product = self.get_object()
        user = self.request.user

        return user == product.owner or user.has_perm("catalog.delete_product")


class ProductContactView(CreateView):
    model = Contact
    fields = ["name", "phone", "message"]
    template_name = "catalog/contacts.html"
    success_url = reverse_lazy("catalog:contacts")

    def form_valid(self, form):
        print(f"Обратная связь: {form.cleaned_data['name']}, тел. {form.cleaned_data['phone']}")
        return super().form_valid(form)


