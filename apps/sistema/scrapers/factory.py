from .base import BaseScraperSoup
from scrape_dados import playwright_soup_scraping



class MaxTitanium(BaseScraperSoup):

    def __init__(self, site, query):
        self.site = site
        self.query = query
        self.search_url = site.url

    def get_scraping_dados(self):
        url = self.search_url.format(query=self.query)
        SELECTORS = {
            "product_card": ".product-card", 
            "name": ".product-card__title",
            "price": ".product-card__priceper"
        }

        data_max = playwright_soup_scraping(url, SELECTORS)

        return data_max


class GrowthScraper(BaseScraperSoup):

    def __init__(self, site, query):
        self.site = site
        self.query = query
        self.search_url = site.url
    
    def get_scraping_dados(self):
        url = self.search_url.format(query=self.query)
        SELECTORS = {
            "name": ".product-card__title",
            "price": ".product-card__priceper"
        }

        data_growth = playwright_soup_scraping(url, SELECTORS)

        return data_growth


class DarkLabScraper(BaseScraperSoup):

    def __init__(self, site, query):
        self.site = site
        self.query = query
        self.search_url = site.url
    
    def get_scraping_dados(self):
        url = self.search_url.format(query=self.query)
        SELECTORS = {
            "product_card": "li.grid__item", 
            "name": ".full-unstyled-link",
            "price": ".price-item--last" 
        }

        data_dark_lab = playwright_soup_scraping(url, SELECTORS)

        return data_dark_lab



class IntegralMedicaScraper(BaseScraperSoup):

    def __init__(self, site, query):
        self.site = site
        self.query = query
        self.search_url = site.url
    
    def get_scraping_dados(self):
        url = self.search_url.format(query=self.query)


    
    
    
    