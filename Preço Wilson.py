import os
import csv
import datetime
import time
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from bs4 import BeautifulSoup

# Caminho do ChromeDriver
chrome_path = r"C:\Users\geova\Documents\chromedriver\chromedriver.exe"

opts = Options()
opts.headless = False  # coloque True para não abrir o navegador

driver = webdriver.Chrome(service=Service(chrome_path), options=opts)

url_base = "https://www.wilsonatacado.com.br/marcas/havaianas-atacado.html"
driver.get(url_base)
time.sleep(5)

todos = []

while True:
    html = driver.page_source
    soup = BeautifulSoup(html, "html.parser")

    nomes = soup.select(".product-item-link")
    precos = soup.select(".price.preco-unidade")

    print(f"Produtos encontrados: {len(nomes)}, Preços encontrados: {len(precos)}")

    for nome, preco in zip(nomes, precos):
        nome_texto = nome.get_text(strip=True)
        preco_texto = preco.get_text(strip=True)

        print(f"{nome_texto} → {preco_texto}")  # MOSTRA NA TELA
        todos.append((nome_texto, preco_texto))

    botao = soup.select_one("a.action.next")

    if botao and botao.get("href"):
        driver.get(botao["href"])
        time.sleep(5)
    else:
        break

driver.quit()

# --- Salvar arquivo diário ---
hoje = datetime.date.today()
nome_arquivo = f"precos_{hoje}.csv"

with open(nome_arquivo, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["Produto", "Preço"])
    for produto, preco in todos:
        w.writerow([produto, preco])

print(f"\nArquivo salvo: {nome_arquivo}")

# --- Comparar com o dia anterior ---
ontem = hoje - datetime.timedelta(days=1)
arquivo_ontem = f"precos_{ontem}.csv"

if os.path.exists(arquivo_ontem):
    print("\n📊 Comparando com o dia anterior...\n")

    # Carregar preços de ontem
    precos_ontem = {}
    with open(arquivo_ontem, encoding="utf-8") as f:
        r = csv.reader(f)
        next(r)
        for produto, preco in r:
            precos_ontem[produto] = preco

    # Comparar
    for produto, preco_hoje in todos:
        preco_antigo = precos_ontem.get(produto)
        if preco_antigo:
            if preco_antigo != preco_hoje:
                print(f"🔺 Mudou: {produto} — de {preco_antigo} para {preco_hoje}")
else:
    print("Sem arquivo de ontem para comparar.")