from django.db import models
from django.contrib.auth.models import User


class Site(models.Model):
    name = models.CharField(max_length=200, unique=True)
    url = models.URLField(max_length=500)
    scraper_key = models.CharField(max_length=500, unique=True)
    is_active = models.BooleanField()

    def __str__(self):
        return self.name
    
    class Meta:
        verbose_name = "Site"
        verbose_name_plural = "Sites"

    
class ProductResult(models.Model):
    site = models.ForeignKey(Site, on_delete=models.CASCADE)
    query = models.CharField(max_length=200)
    title = models.CharField(max_length=200)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    image_url = models.URLField(max_length=500, null=True, blank=True)
    rating = models.FloatField(null=True, blank=True)
    link = models.URLField(null=True, blank=True)
    fetched_at = models.DateTimeField(auto_now_add=True)
    tags = models.JSONField(default=list, null=True, blank=True)

    def __str__(self):
        return f"{self.site} - {self.title}"

    class Meta:
        ordering = ['price']


class Faq(models.Model):
    titulo = models.CharField(max_length=500, verbose_name="Título")
    texto = models.CharField()

    def __str__(self):
        return self.titulo
    
    class Meta:
        verbose_name = "Faq"

class HistoricoBusca(models.Model):
    usuario = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Usuário")
    termo_busca = models.CharField(max_length=255, verbose_name="Pesquisa do usuário")
    data_busca = models.DateTimeField(auto_now=True, verbose_name="Data de busca")

    def __str__(self):
        return f"{self.usuario.username} buscou por '{self.termo_busca}'"
    
    class Meta:
        verbose_name = "Histórico de Busca"
        verbose_name_plural = "Históricos de Busca"
        ordering = ['-data_busca']

class Alerta(models.Model):
    usuario = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Usuário")
    produto_alerta = models.ForeignKey(ProductResult, on_delete=models.CASCADE, verbose_name="Produto")
    preco_alerta = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Preço para o alerta")

    def __str__(self):
        return f"alerta do usuário {self.usuario}"

    class Meta:
        verbose_name = "Alerta"
        verbose_name_plural = "Alertas"