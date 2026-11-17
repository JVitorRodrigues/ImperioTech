import os
import redis as biblioteca_redis
from dotenv import load_dotenv

load_dotenv()  # lê o arquivo .env

endereco_redis = os.getenv("REDIS_HOST")
porta_redis = os.getenv("REDIS_PORT")
usuario_redis = os.getenv("REDIS_USERNAME", "default")
senha_redis = os.getenv("REDIS_PASSWORD")
usar_ssl = os.getenv("REDIS_SSL", "false").lower() == "true"

if not all([endereco_redis, porta_redis, senha_redis]):
    raise ValueError("Configurações do Redis não encontradas no .env")

redis_cliente = biblioteca_redis.Redis(
    host=endereco_redis,
    port=int(porta_redis),
    username=usuario_redis,
    password=senha_redis,
    ssl=usar_ssl,
    decode_responses=True,
    socket_connect_timeout=5,
)


def testar_conexao():
    """Retorna True se o Redis responder ao ping."""
    try:
        return bool(redis_cliente.ping())
    except Exception as erro:
        print("Erro ao conectar com Redis:", erro)
        return False