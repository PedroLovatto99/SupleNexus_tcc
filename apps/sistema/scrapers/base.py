from abc import ABC, abstractmethod


class BaseScraperSoup(ABC):

    def __init__(self, name):
        self.name = name

    @abstractmethod
    def get_scraping_dados(self, query):
        pass


class BaseApi(ABC):  # Possivelmente vou utilizar com sites que tem api e não preciso fazer scraping

    def __init__(self, name):
        self.name = name

    @abstractmethod
    def get_api_dados(self, query):
        pass
