import requests
from bs4 import BeautifulSoup
from playwright.async_api import async_playwright, TimeoutError 
import time

SCRAPINGBEE_KEY = 'I1W5ZETRTHU7GSEJITRYVKXVKQV349ZONR4RB5HRH4GRSNESFVBFJVK3J9USNT1KEG03U2BV035J2AM8' # colocar no arquivo .env depois

async def playwright_soup_scraping(url, selectors):
    all_products = []
    browser = None 

    try:
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            page = await browser.new_page()
            await page.goto(url, timeout=60000)

            while True:
                await page.wait_for_selector(selectors["product_card"], state="attached", timeout=15000)
                await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                time.sleep(2)

                html_content = await page.content()
                soup = BeautifulSoup(html_content, 'html.parser')
                cards_de_produto = soup.select(selectors["product_card"])

                for card in cards_de_produto:
                    nome_tag = card.select_one(selectors["name"])
                    preco_tag = card.select_one(selectors["price"])            
                    link_tag = card.select_one(selectors.get("link"))      
                    rating_tag = card.select_one(selectors.get("rating"))   
                    image_tag = card.select_one(selectors.get("image"))     
                    
                    if nome_tag and preco_tag:
                        nome = nome_tag.text.strip()
                        preco = preco_tag.text.strip()
                        
                        link = link_tag['href'] if link_tag and link_tag.has_attr('href') else None
                        avaliacao = rating_tag['aria-label'].strip() if rating_tag and rating_tag.has_attr('aria-label') else None
                        imagem_url = image_tag['src'] if image_tag and image_tag.has_attr('src') else None

                        all_products.append({
                            "name": nome,
                            "price": preco,
                            "rating": avaliacao,  
                            "link": link,      
                            "image_url": imagem_url 
                        })

                page_num = 1
                proxima_pagina_texto = str(page_num + 1)
                next_button = page.locator(f'a:text-is("{proxima_pagina_texto}")')

                if await next_button.count() > 0:
                    await next_button.first.click()
                    await page.wait_for_load_state('networkidle', timeout=30000) 
                    page_num += 1
                else:
                    break
            
    except TimeoutError:
        print(f"Erro: Timeout ao tentar carregar ou encontrar elementos na URL: {url}")
    except Exception as e:
        print(f"Ocorreu um erro inesperado: {e}")
    finally:
        if browser:
            await browser.close()
            
    return all_products

def scrapingbee_scrap():
    pass