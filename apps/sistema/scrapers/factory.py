from .base import BaseScraper

class MaxTitanium(BaseScraper):

    def __init__(self, site, query):
        self.site = site
        self.query = query
        self.search_url = site.url

    def scrape_dados(self):
        url = self.search_url.format(query=self.query)
        # aqui tem q colocar o resto


class GrowthScraper(BaseScraper):

    def __init__(self):
        super.__init__("Growth")
        self.search_url = "https://www.gsuplementos.com.br/busca?q={query}"
    
    
    