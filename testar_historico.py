from configuracoes.redis import redis_cliente

chave_historico = "recentes:visitante_teste"
limite_historico = 3  # guarda só os 3 últimos

produtos_vistos = ["produto_001", "produto_002", "produto_003", "produto_001", "produto_004"]

for identificador in produtos_vistos:
    redis_cliente.lrem(chave_historico, 0, identificador)  # remove repetição
    redis_cliente.lpush(chave_historico, identificador)    # coloca no início
    redis_cliente.ltrim(chave_historico, 0, limite_historico - 1)  # mantém só os 3 primeiros

redis_cliente.expire(chave_historico, 86400)  # expira em 24 horas

historico = redis_cliente.lrange(chave_historico, 0, -1)

print("Produtos visualizados recentemente (do mais novo ao mais antigo):")
for produto in historico:
    print("-", produto)

print("Expira em", redis_cliente.ttl(chave_historico), "segundos")