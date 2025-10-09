from django.contrib import admin
from .models import Site, ProductResult, Faq, HistoricoBusca, Alerta

admin.site.register(Site)
admin.site.register(ProductResult)
admin.site.register(Faq)
admin.site.register(HistoricoBusca)
admin.site.register(Alerta)