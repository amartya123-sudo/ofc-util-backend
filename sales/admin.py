from django.contrib import admin

from .models import (
    Sale,
    Item,
    SaleItem
)
admin.site.register(Sale)
admin.site.register(Item)
admin.site.register(SaleItem)