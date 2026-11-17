from configuracoes.redis import redis_cliente, testar_conexao

if testar_conexao():
    print("Conexão com Redis realizada com sucesso!")

    redis_cliente.set("nome_loja", "Império Tech")
    print("Nome recuperado:", redis_cliente.get("nome_loja"))

    redis_cliente.expire("nome_loja", 60)
    print("Expiração configurada para 60 segundos.")