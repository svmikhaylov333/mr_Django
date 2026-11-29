from django.core.cache import cache

from catalog.models import Product
from config.settings import CACHE_ENABLED



def get_products_from_cache():
    """Получения данных из кеша, если кеш пуст, то данные из БД"""
    if not CACHE_ENABLED:
        return Product.objects.all()
    key ="products_list"
    products = cache.get(key)
    if products is not None:
        return products
    products = list(Product.objects.all())
    cache.set(key, products, 60 * 15)
    return products

def get_products_by_category(category_id):
    """Возвращает продукты конкретной категории"""
    if not CACHE_ENABLED:
        return Product.objects.filter(category_id=category_id).select_related('category')

    key = f"category_{category_id}"
    products = cache.get(key)

    if products is not None:
        return products
    products = list(Product.objects.filter(category_id=category_id).select_related('category'))
    cache.set(key, products, 60 * 15)
    return products