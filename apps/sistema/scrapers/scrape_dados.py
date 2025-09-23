import requests
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright, TimeoutError
import time
import re
from urllib.parse import urljoin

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
                print(f"\n--- Analisando a Página {page_num} ---")
                try:
                    page.wait_for_selector(selectors["product_card"], state="attached", timeout=20000)
                except TimeoutError:
                    print("Não foram encontrados cards de produto nesta página. Finalizando.")
                    break
                page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                time.sleep(2)
                html_content = page.content()
                soup = BeautifulSoup(html_content, 'html.parser')
                cards_de_produto = soup.select(selectors["product_card"])

                if not cards_de_produto:
                    break

                for card in cards_de_produto:
                    nome_tag = card.select_one(selectors.get("name"))
                    preco_tag = card.select_one(selectors.get("price"))
                    image_tag = card.select_one(selectors.get("image"))
                    link_tag = card.select_one(selectors.get("link"))

                    if nome_tag:
                        preco_final = None
                        if preco_tag:
                            texto_completo_preco = preco_tag.text.strip()
                            # Usa regex para encontrar o padrão 'R$ XX,XX' no texto
                            match = re.search(r'R\$\s*([\d\.,]+)', texto_completo_preco)
                            if match:
                                # Pega apenas a parte do número (ex: "64,90")
                                preco_final = match.group(1)

                        imagem_url = image_tag['src'] if image_tag and image_tag.has_attr('src') else None
                        link_relativo = link_tag['href'] if link_tag and link_tag.has_attr('href') else "Link não encontrado"
                        link_completo = urljoin(url, link_relativo)  # Concatena a URL base com o link relativo

                        all_products.append({
                            "name": nome_tag.text.strip(),
                            "price": preco_final,
                            "image_url": imagem_url,
                            "link": link_completo
                            
                        })
                next_button = page.locator('.pagination-arrow--next, a.next, [aria-label="Próxima página"]')
                if next_button.count() == 0:
                    break
                is_disabled = "disabled" in (next_button.get_attribute("class") or "")
                if is_disabled:
                    break
                print("Indo para a próxima página...")
                next_button.click()
                page.wait_for_load_state('networkidle')
                page_num += 1

    except Exception as e:
        print(f"Ocorreu um erro inesperado durante o scraping: {e}")

    return all_products

def scrapingbee_scrap():
    pass