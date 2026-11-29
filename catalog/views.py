from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import Q
from django.shortcuts import get_object_or_404, render
from django.views.generic import DetailView, ListView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy, reverse
from django.core.cache import cache
from django.http import Http404

from .forms import ProductForm, ProductModeratorForm
from .models import Contact, Product, Category
from .service import get_products_from_cache, get_products_by_category


class ProductListView(ListView):
    model = Product
    template_name = "catalog/product_list.html"

    def get_queryset(self):
        all_products = get_products_from_cache()
        user = self.request.user

        if user.is_authenticated and user.has_perm("catalog.can_unpublish_product"):
            return all_products
        if not user.is_authenticated:
            return [p for p in all_products if p.is_published]
        return [p for p in all_products if p.is_published or p.owner == user]

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.all()
        return context


class ProductDetailView(LoginRequiredMixin, DetailView):
    model = Product

    def get_object(self, queryset=None):
        pk = self.kwargs.get('pk')
        key = f"product_detail_{pk}"
        product = cache.get(key)

        if not product:
            product =  get_object_or_404(Product, pk=pk)
            cache.set(key, product, 60 * 15)

        user = self.request.user
        if not product.is_published:
            if not user.is_authenticated:
                raise Http404("Продукт не найден")
            if user != product.owner and not user.has_perm("catalog.can_unpublish_product") and not user.is_superuser:
                raise Http404("Продукт не найден")

        return product



class ProductCreateView(LoginRequiredMixin, CreateView):
    model = Product
    form_class = ProductForm
    template_name = "catalog/product_create.html"
    success_url = reverse_lazy("catalog:products_list")


    def form_valid(self, form):
        # product = form.save()
        # user = self.request.user
        # product.owner = user
        # product.save()
        # return super().form_valid(form)
        form.instance.owner = self.request.user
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



def products_by_category(request, category_id):
    category = get_object_or_404(Category, pk=category_id)
    products = get_products_by_category(category_id)
    user = request.user
    if user.is_authenticated and user.has_perm("catalog.can_unpublish_product"):
        filtered_products = products
    else:
        filtered_products = [p for p in products if p.is_published or p.owner == user]
    return render(request, 'catalog/category_products.html', {
        'category': category,
        'products': filtered_products
    })


