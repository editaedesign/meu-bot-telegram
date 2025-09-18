import telegram
import requests
from telegram.ext import Application, CommandHandler, MessageHandler, filters

# Substitua com o token do seu bot do Telegram
TOKEN = '8487912946:AAGZiKD9bUrgwt2nb00HnwSQGD0aVrHISYk'

# A API do Hugging Face não exige chave nem pagamento para este modelo
API_URL = "https://api-inference.huggingface.co/models/google/flan-t5-large"

async def start(update, context):
    await update.message.reply_text("Olá! Eu sou seu novo agente de IA. Digite sua pergunta, e eu responderei.")

async def responder_pergunta(update, context):
    pergunta = update.message.text
    
    # Ignora mensagens de comando para evitar loops
    if pergunta.startswith('/'):
        return

    # Prepara os dados para a requisição à API
    payload = {"inputs": pergunta}

    try:
        # Envia a pergunta para a API do Hugging Face
        response = requests.post(API_URL, json=payload)
        
        # O modelo pode levar um tempo para carregar. Se a resposta for 503, ele ainda está carregando.
        if response.status_code == 503:
            await update.message.reply_text("O modelo de IA está carregando. Por favor, espere um momento e tente novamente.")
            return

        # Captura a resposta da API em formato JSON
        resposta_json = response.json()
        
        # A API pode retornar um erro, então verificamos a estrutura
        if isinstance(resposta_json, list) and 'generated_text' in resposta_json[0]:
            resposta_texto = resposta_json[0]['generated_text']
        else:
            resposta_texto = "Desculpe, não consegui gerar uma resposta. Tente reformular a pergunta."
        
        await update.message.reply_text(resposta_texto)
        
    except requests.exceptions.RequestException as e:
        print(f"Erro de conexão: {e}")
        await update.message.reply_text("Ocorreu um erro ao me comunicar com a IA. Tente novamente mais tarde.")
    except Exception as e:
        print(f"Erro inesperado: {e}")
        await update.message.reply_text("Desculpe, ocorreu um erro. Tente novamente mais tarde.")

def main():
    application = Application.builder().token(TOKEN).build()

    # Handler para o comando /start
    application.add_handler(CommandHandler("start", start))
    
    # Handler para todas as mensagens de texto que não são comandos
    application.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), responder_pergunta))

    application.run_polling()

if __name__ == '__main__':
    main()