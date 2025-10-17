from .scrape_dados import playwright_soup_scraping

def search_max_titanium(query):

    print("Iniciando scraping na Max Titanium...")
    url_template = "https://www.maxtitanium.com.br/busca?q={query}"
    url = url_template.format(query=query)
    
    SELECTORS = {
        "product_card": ".product-card",
        "name": ".product-card__title",
        "price": ".product-card__priceper",
        "rating": ".trustvox-stars", 
        "image": "img.product-card__img",
        "link": "a.aud-w-full", 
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
        "image": "img[data-v-2c14d659]",
        "link": "a.vitrine-prod",
    }

    dados_coletados = playwright_soup_scraping(url, SELECTORS)
    return dados_coletados


def search_darklab(query):

    print("Iniciando scraping na dark lab...")
    url_template = "https://darklabsuplementos.com.br/search?q={query}"
    url = url_template.format(query=query)

    SELECTORS = {
        "product_card": "li.grid__item", 
        "name": ".full-unstyled-link",
        "price": ".price-item--sale",
        "image": ".card__media img",
        "link": "a.overlay-link"
    }

    dados_coletados = playwright_soup_scraping(url, SELECTORS)
    return dados_coletados


def search_integralmedica(query):

    print("Iniciando scraping na integralmédica...")
    url_template = "https://www.integralmedica.com.br/{query}?_q={query}"
    url = url_template.format(query=query)

    SELECTORS = {
        "product_card": ".vtex-product-summary-2-x-containerNormal", 
        "name": ".vtex-product-summary-2-x-productBrand",
        "price": ".vtex-product-price-1-x-sellingPriceValue",
        "image": "img.vtex-product-summary-2-x-image",
        "link": ".vtex-product-summary-2-x-clearLink"
    }

    dados_coletados = playwright_soup_scraping(url, SELECTORS)
    return dados_coletados
    

def search_dux(query):

    print("Iniciando scraping na dux...")
    url_template = "https://www.duxhumanhealth.com/{query}?_q={query}&map=ft"
    url = url_template.format(query=query)

    SELECTORS = {
    "product_card": 'div.vtex-search-result-3-x-galleryItem',
    "name": 'h2.duxnutrition-dupagency-components-0-x-shelfName',
    "price": 'span.duxnutrition-dupagency-components-0-x-shelfPriceBest',
    "image": 'img.duxnutrition-dupagency-components-0-x-imageElement',
    "link": 'a.duxnutrition-dupagency-components-0-x-shelfItemLink'
    }

    dados_coletados = playwright_soup_scraping(url, SELECTORS)
    return dados_coletados



def search_soldiers(query):

    print("Iniciando scraping na soldiers...")
    url_template = "https://www.soldiersnutrition.com.br/#&search-term={query}"
    url = url_template.format(query=query)

    SELECTORS = {
    "product_card": 'div.listagem-item',
    "name": 'a.nome-produto',
    "price": 'strong.preco-promocional',
    "image": 'img.imagem-principal',
    "link": 'a.produto-sobrepor'
    }

    dados_coletados = playwright_soup_scraping(url, SELECTORS)
    return dados_coletados

def search_blackskull(query):

    print("Iniciando scraping na black skull...")
    url_template = "https://www.blackskullusa.com.br/{query}?_q={query}&map=ft"
    url = url_template.format(query=query)

    SELECTORS = {
    "product_card": 'section.vtex-product-summary-2-x-container',
    "name": 'h3.vtex-product-summary-2-x-productNameContainer',
    "price": 'span.vtex-product-price-1-x-sellingPriceValue',
    "image": 'img.vtex-product-summary-2-x-imageNormal',
    "link": 'a.vtex-product-summary-2-x-clearLink'
    }

    dados_coletados = playwright_soup_scraping(url, SELECTORS)
    return dados_coletados

# def search_nutrify(query):

#     print("Iniciando scraping na nutrify...")
#     url_template = "https://www.nutrify.com.br/{query}?_q={query}&map=ft"
#     url = url_template.format(query=query)

#     SELECTORS = {
#     "product_card": '[class*="productNameContainer"]',
#     "name": '[class*="shelfPrice"]',
#     "price": '[class*="shelfPrice"]',
#     "image": 'img[class*="image"]',
#     "link": 'a[class*="clearLink"]'
#     }

#     dados_coletados = playwright_soup_scraping(url, SELECTORS)
#     return dados_coletados