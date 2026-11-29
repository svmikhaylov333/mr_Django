from django.urls import include, path
from django.views.decorators.cache import cache_page

from catalog.apps import CatalogConfig
from catalog.views import (ProductContactView, ProductDetailView,
                           ProductListView, ProductUpdateView, ProductCreateView, ProductDeleteView,
                           products_by_category, )

app_name = CatalogConfig.name


urlpatterns = [
    path("", ProductListView.as_view(), name="products_list"),
    # path("products/<int:pk>/", cache_page(60)(ProductDetailView.as_view()), name="product_detail"),
    path("products/create/", ProductCreateView.as_view(), name="product_create"),
    path("products/<int:pk>/delete/", ProductDeleteView.as_view(), name="product_delete"),
    path("products/<int:pk>/", ProductDetailView.as_view(), name="product_detail"),
    path("contacts/", ProductContactView.as_view(), name="contacts"),
    path("products/<int:pk>/update", ProductUpdateView.as_view(), name="product_update"),
    path("categories/<int:category_id>/", products_by_category, name="category_products"),
]
