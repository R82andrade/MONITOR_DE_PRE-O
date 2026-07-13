import os
import smtplib
from email.mime.text import MIMEText

import requests
from bs4 import BeautifulSoup
from datetime import datetime
import csv
import schedule
import time
from dotenv import load_dotenv

load_dotenv()

ARQUIVO_HISTORICO = "historico_precos.csv"
EMAIL_REMETENTE = os.getenv("EMAIL_REMETENTE")
SENHA_APP = os.getenv("SENHA_APP")
EMAIL_DESTINATARIO = os.getenv("EMAIL_DESTINATARIO")


def enviar_email(assunto, corpo):
    if not all([EMAIL_REMETENTE, SENHA_APP, EMAIL_DESTINATARIO]):
        print("[ERRO] Credenciais de e-mail não configuradas no arquivo .env")
        return

    mensagem = MIMEText(corpo)
    mensagem["Subject"] = assunto
    mensagem["From"] = EMAIL_REMETENTE
    mensagem["To"] = EMAIL_DESTINATARIO

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as servidor:
            servidor.login(EMAIL_REMETENTE, SENHA_APP)
            servidor.send_message(mensagem)
        print("[E-MAIL] Enviado com sucesso.")
    except Exception as erro:
        print(f"[ERRO] Falha ao enviar e-mail: {erro}")


def buscar_preco(url):
    """Acessa a página do produto e devolve o preço atual (float)."""
    resposta = requests.get(url)
    soup = BeautifulSoup(resposta.content, "html.parser")
    tag_preco = soup.find("p", class_="price_color")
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


def comparar_precos(nome_produto, preco_novo, preco_anterior):
    """Devolve uma mensagem comparando o preço novo com o anterior."""
    if preco_anterior is None:
        return "Primeira vez monitorando este produto. Nada para comparar ainda."
    elif preco_novo > preco_anterior:
        return f"⬆ O preço subiu! De £{preco_anterior} para £{preco_novo}"
    elif preco_novo < preco_anterior:
        assunto = f"Preço caiu: {nome_produto}"
        corpo = f"O preço de '{nome_produto}' caiu de £{preco_anterior} para £{preco_novo}!"
        enviar_email(assunto, corpo)
        return f"⬇ O preço caiu! De £{preco_anterior} para £{preco_novo} (e-mail enviado)"
    else:
        return f"➡ O preço não mudou. Continua £{preco_novo}"


def monitorar_produto(nome_produto, url):
    """Função principal: busca, compara, salva e informa o resultado."""
    preco_novo = buscar_preco(url)
    preco_anterior = buscar_ultimo_preco_salvo(nome_produto)

    mensagem = comparar_precos(nome_produto, preco_novo, preco_anterior)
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
