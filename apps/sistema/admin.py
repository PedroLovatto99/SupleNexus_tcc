from django.contrib import admin
from .models import Site, ProductResult, Faq, HistoricoBusca

admin.site.register(Site)
admin.site.register(ProductResult)
admin.site.register(Faq)
admin.site.register(HistoricoBusca)