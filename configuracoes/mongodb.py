import os
import certifi
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv()

endereco_mongodb = os.getenv("MONGODB_URI")
nome_banco = os.getenv("MONGODB_DATABASE")

if not endereco_mongodb or not nome_banco:
    raise ValueError("Configurações do MongoDB não encontradas no .env")

cliente_mongodb = MongoClient(
    endereco_mongodb,
    tlsCAFile=certifi.where(),
    serverSelectionTimeoutMS=8000,
)

banco_dados = cliente_mongodb[nome_banco]
colecao_produtos = banco_dados["produtos"]


def testar_conexao():
    """Retorna True se o MongoDB responder ao ping."""
    try:
        cliente_mongodb.admin.command("ping")
        return True
    except Exception as erro:
        print("Erro ao conectar com MongoDB:", erro)
        return False