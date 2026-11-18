from configuracoes.redis import redis_cliente

LIMITE_HISTORICO = 4       # guarda os 4 últimos produtos vistos
EXPIRACAO_SEGUNDOS = 86400  # apaga sozinho depois de 24 horas


def _chave(id_visitante):
    return f"recentes:{id_visitante}"


def registrar_visualizacao(id_visitante, id_produto):
    """Guarda o produto no início da lista do visitante, sem repetir."""
    try:
        chave = _chave(id_visitante)
        redis_cliente.lrem(chave, 0, id_produto)   # remove se já estava
        redis_cliente.lpush(chave, id_produto)     # coloca como o mais novo
        redis_cliente.ltrim(chave, 0, LIMITE_HISTORICO - 1)
        redis_cliente.expire(chave, EXPIRACAO_SEGUNDOS)
    except Exception as erro:
        # Se o Redis cair, o catálogo continua funcionando
        print("Redis indisponível:", erro)


def listar_recentes(id_visitante):
    """Devolve os ids dos produtos vistos, do mais novo ao mais antigo."""
    try:
        return redis_cliente.lrange(_chave(id_visitante), 0, -1)
    except Exception as erro:
        print("Redis indisponível:", erro)
        return []