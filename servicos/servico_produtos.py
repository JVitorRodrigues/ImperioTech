import re

from bson import ObjectId

from configuracoes.mongodb import colecao_produtos


def _preparar(produto):
    """O _id do Mongo é um objeto; o HTML precisa dele como texto."""
    produto["id"] = str(produto["_id"])
    return produto


def listar_categorias():
    """Lista os nomes das categorias que têm produtos ativos."""
    categorias = colecao_produtos.distinct("categoria", {"ativo": True})
    return sorted(categorias)


def listar_produtos_ativos(categoria=None, busca=None):
    """
    Busca no MongoDB os produtos ativos.
    - categoria: filtra por categoria exata
    - busca: filtra pelo nome (sem diferenciar maiúsculas de minúsculas)
    """
    filtro = {"ativo": True}

    if categoria:
        filtro["categoria"] = categoria

    if busca:
        filtro["nome"] = {"$regex": re.escape(busca), "$options": "i"}

    produtos = colecao_produtos.find(filtro).sort([("destaque", -1), ("nome", 1)])
    return [_preparar(produto) for produto in produtos]


def buscar_produto(id_produto):
    """Busca um produto ativo pelo id. Devolve None se não existir."""
    if not ObjectId.is_valid(id_produto):
        return None
    produto = colecao_produtos.find_one({"_id": ObjectId(id_produto), "ativo": True})
    return _preparar(produto) if produto else None


def buscar_produtos_por_ids(ids):
    """Busca vários produtos de uma vez, mantendo a ordem da lista de ids."""
    ids_validos = [i for i in ids if ObjectId.is_valid(i)]
    documentos = colecao_produtos.find(
        {"_id": {"$in": [ObjectId(i) for i in ids_validos]}, "ativo": True}
    )
    por_id = {str(doc["_id"]): doc for doc in documentos}
    return [_preparar(por_id[i]) for i in ids_validos if i in por_id]


def cadastrar_produto(dados):
    """Grava um novo produto no MongoDB e devolve o id criado."""
    produto = {
        "nome": dados["nome"],
        "descricao": dados["descricao"],
        "preco": dados["preco"],
        "categoria": dados["categoria"],
        "marca": dados["marca"],
        "imagem": dados["imagem"],
        "estoque": dados["estoque"],
        "ativo": dados["ativo"],
        "destaque": False,
    }
    resultado = colecao_produtos.insert_one(produto)
    return resultado.inserted_id