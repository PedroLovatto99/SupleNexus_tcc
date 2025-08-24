from django.db import models


class Site(models.Model):
    name = models.CharField(max_length=200, unique=True)
    url = models.URLField(max_length=500)
    scraper_key = models.CharField(max_length=500, unique=True)
    is_active = models.BooleanField()

    def __str__(self):
        return self.name
    
class ProductResult(models.Model):
    site = models.ForeignKey(Site, on_delete=models.CASCADE)
    query = models.CharField(max_length=200)
    title = models.CharField(max_length=200)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    image_url = models.URLField(max_length=500, null=True, blank=True)
    rating = models.FloatField(null=True, blank=True)
    link = models.URLField(null=True, blank=True)
    fetched_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.site + " - " + self.title

    class Meta:
        ordering = ['price']
