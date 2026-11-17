from configuracoes.mongodb import colecao_produtos


def listar_produtos_ativos():
    """Busca no MongoDB os produtos ativos, do mais novo ao mais antigo."""
    produtos = list(colecao_produtos.find({"ativo": True}).sort("_id", -1))

    for produto in produtos:
        # O _id do Mongo é um objeto; o HTML precisa dele como texto
        produto["id"] = str(produto["_id"])

    return produtos