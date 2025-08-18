from abc import ABC, abstractmethod


class BaseScraper(ABC):

    def __init__(self, name):
        self.name = name

    @abstractmethod
    def scrape_dados(self, query):
        pass


class BaseApi(ABC):  # Possivelmente vou utilizar com sites que tem api e não preciso fazer scraping

    def __init__(self, name):
        self.name = name

    @abstractmethod
    def get_dados(self, query):
        pass
