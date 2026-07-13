Monitor de Preços

Um script em Python que monitora o preço de produtos automaticamente, mantém um histórico de preços e envia uma notificação por e-mail sempre que o preço cai.

Este projeto foi construído como exercício de aprendizado de web scraping, automação e boas práticas de organização de código em Python.

✨ Funcionalidades


🔎 Coleta o preço atual de um ou mais produtos a partir de páginas web (web scraping)
📊 Salva um histórico de preços em CSV, com data e hora de cada verificação
🔁 Compara o preço mais recente com o último preço salvo
📧 Envia um e-mail automático quando o preço de um produto cai
⏰ Roda em segundo plano, verificando os preços em intervalos definidos (ex: a cada hora)
🗂️ Suporta monitorar vários produtos ao mesmo tempo


🛠️ Tecnologias utilizadas


Python 3
requests — requisições HTTP
beautifulsoup4 — extração de dados do HTML
schedule — agendamento de tarefas
python-dotenv — variáveis de ambiente para credenciais
smtplib (biblioteca padrão do Python) — envio de e-mails
