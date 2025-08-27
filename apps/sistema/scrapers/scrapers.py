from .scrape_dados import playwright_soup_scraping


# class MaxTitanium(BaseScraperSoup):
#     def __init__(self, site, query):
#         self.site = site
#         self.query = query
#         self.search_url = site.url

#     async def get_scraping_dados(self):
#         url = self.search_url.format(query=self.query)
#         SELECTORS = {
#             "product_card": ".product-card", 
#             "name": ".product-card__title",
#             "price": ".product-card__priceper"
#         }

#         data_max = await playwright_soup_scraping(url, SELECTORS)
#         return data_max


# class GrowthScraper(BaseScraperSoup):

#     def __init__(self, site, query):
#         self.site = site
#         self.query = query
#         self.search_url = site.url
    
#     def get_scraping_dados(self):
#         url = self.search_url.format(query=self.query)
#         SELECTORS = {
#             "name": ".product-card__title",
#             "price": ".product-card__priceper"
#         }

#         data_growth = playwright_soup_scraping(url, SELECTORS)

#         return data_growth


# class DarkLabScraper(BaseScraperSoup):

#     def __init__(self, site, query):
#         self.site = site
#         self.query = query
#         self.search_url = site.url
    
#     def get_scraping_dados(self):
#         url = self.search_url.format(query=self.query)
#         SELECTORS = {
#             "product_card": "li.grid__item", 
#             "name": ".full-unstyled-link",
#             "price": ".price-item--last" 
#         }

#         data_dark_lab = playwright_soup_scraping(url, SELECTORS)

#         return data_dark_lab

# class IntegralMedicaScraper(BaseScraperSoup):

#     def __init__(self, site, query):
#         self.site = site
#         self.query = query
#         self.search_url = site.url
    
#     def get_scraping_dados(self):
#         url = self.search_url.format(query=self.query)

def search_max_titanium(query):

    print("Iniciando scraping na Max Titanium...")
    url_template = "https://www.maxtitanium.com.br/busca?q={query}"
    url = url_template.format(query=query)
    
    SELECTORS = {
        "product_card": ".product-card",
        "name": ".product-card__title",
        "price": ".product-card__priceper",
        "image": "img.product-card__img"
    }

    dados_coletados = playwright_soup_scraping(url, SELECTORS)
    return dados_coletados


def search_growth(query):

    print("Iniciando scraping na Growth...")
    url_template = "https://www.gsuplementos.com.br/busca?busca={query}"
    url = url_template.format(query=query)

    SELECTORS = {
        "product_card": ".cardprod", 
        "name": ".cardprod-nomeProduto-t1",
        "price": ".cardprod-valor" ,
        "image": "img[data-v-2c05bcdd]"
    }
