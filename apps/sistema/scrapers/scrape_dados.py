import requests
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
import time

SCRAPINGBEE_KEY = 'I1W5ZETRTHU7GSEJITRYVKXVKQV349ZONR4RB5HRH4GRSNESFVBFJVK3J9USNT1KEG03U2BV035J2AM8' # colocar no arquivo .env depois

def playwright_soup_scraping(url, selectors):

    all_products = []

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            page.goto(url, timeout=60000)
            page_num = 1

            while True:
                page.wait_for_selector(selectors["product_card"], state="attached", timeout=15000)
                page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                time.sleep(2)

                html_content = page.content()
                browser.close()
                soup = BeautifulSoup(html_content, 'html.parser')
                cards_de_produto = soup.select(selectors["product_card"])

                for card in cards_de_produto:
                    nome_tag = card.select_one(selectors["name"])
                    preco_tag = card.select_one(selectors["price"])
                    if nome_tag and preco_tag:
                        nome = nome_tag.text.strip()
                        preco = preco_tag.text.strip()
                        if "exemplo" not in nome.lower():
                            product_data = nome, preco
                            all_products.append(product_data)

                proxima_pagina = page_num + 1
                next_button = page.locator(f'a:text-is("{proxima_pagina}")')

                if next_button.count() > 0:
                    next_button.click()
                    page.wait_for_load_state('networkidle')
                    page_num += 1
                else:
                    break
            
            browser.close()

        return all_products
        
    except requests.RequestException as e:
        print(f"Erro ao acessar a url: {e}")

    except Exception as e:
        print(f"Ocorreu um erro: {e}")


def scrapingbee_scrap():
    pass