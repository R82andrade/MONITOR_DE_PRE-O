import requests
from bs4 import BeautifulSoup
from datetime import datetime
import csv
import os
import schedule
import time

ARQUIVO_HISTORICO = "historico_precos.csv"


def buscar_preco(url):
    """Acessa a página do produto e devolve o preço atual (float)."""
    try:
        resposta = requests.get(url, timeout=10)
        resposta.raise_for_status()
    except requests.RequestException as erro:
        print(f"[ERRO] Não foi possível acessar {url}: {erro}")
        return None

    soup = BeautifulSoup(resposta.content, "html.parser")
    tag_preco = soup.find("p", class_="price_color")
    if tag_preco is None:
        print(f"[ERRO] Não foi possível localizar o preço em {url}")
        return None

    preco_texto = tag_preco.text
    preco_numero = float(preco_texto.replace("£", ""))
    return preco_numero


def buscar_ultimo_preco_salvo(nome_produto):
    """Procura no histórico o preço mais recente salvo para esse produto."""
    if not os.path.exists(ARQUIVO_HISTORICO):
        return None

    with open(ARQUIVO_HISTORICO, "r", encoding="utf-8") as arquivo:
        linhas = list(csv.reader(arquivo))

    for linha in reversed(linhas):
        if linha[1] == nome_produto:
            return float(linha[2])

    return None


def salvar_no_historico(nome_produto, preco):
    """Adiciona uma nova linha no CSV: data, nome do produto, preço."""
    agora = datetime.now()
    data_formatada = agora.strftime("%Y-%m-%d %H:%M")

    with open(ARQUIVO_HISTORICO, "a", newline="", encoding="utf-8") as arquivo:
        escritor = csv.writer(arquivo)
        escritor.writerow([data_formatada, nome_produto, preco])


def comparar_precos(preco_novo, preco_anterior):
    """Devolve uma mensagem comparando o preço novo com o anterior."""
    if preco_anterior is None:
        return "Primeira vez monitorando este produto. Nada para comparar ainda."
    elif preco_novo > preco_anterior:
        return f"⬆ O preço subiu! De £{preco_anterior} para £{preco_novo}"
    elif preco_novo < preco_anterior:
        return f"⬇ O preço caiu! De £{preco_anterior} para £{preco_novo}"
    else:
        return f"➡ O preço não mudou. Continua £{preco_novo}"


def monitorar_produto(nome_produto, url):
    """Função principal: busca, compara, salva e informa o resultado."""
    preco_novo = buscar_preco(url)
    preco_anterior = buscar_ultimo_preco_salvo(nome_produto)

    mensagem = comparar_precos(preco_novo, preco_anterior)
    print(f"[{nome_produto}] {mensagem}")

    salvar_no_historico(nome_produto, preco_novo)


produtos = [
    {
        "nome": "A Light in the Attic",
        "url": "https://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html"
    },
    {
        "nome": "Tipping the Velvet",
        "url": "https://books.toscrape.com/catalogue/tipping-the-velvet_999/index.html"
    },
    {
        "nome": "Soumission",
        "url": "https://books.toscrape.com/catalogue/soumission_998/index.html"
    },
]


def monitorar_todos_produtos():
    for produto in produtos:
        monitorar_produto(produto["nome"], produto["url"])


# Para teste: roda a cada 10 segundos.
# Depois, quando for usar de verdade, troca para schedule.every(1).hours
schedule.every(10).seconds.do(monitorar_todos_produtos)


if __name__ == "__main__":
    print("Monitor iniciado. Pressione Ctrl+C para parar.")
    monitorar_todos_produtos()

    while True:
        schedule.run_pending()
        time.sleep(1)
