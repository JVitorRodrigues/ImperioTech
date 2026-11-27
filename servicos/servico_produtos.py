import re
import uuid

from bson import ObjectId

from configuracoes.mongodb import colecao_produtos


def _preparar(produto):
    """O _id do Mongo é um objeto; o HTML precisa dele como texto."""
    produto["id"] = str(produto["_id"])
    return produto


# ---------- Consultas públicas (só produtos ativos) ----------

def listar_categorias():
    """Lista os nomes das categorias que têm produtos ativos."""
    categorias = colecao_produtos.distinct("categoria", {"ativo": True})
    return sorted(categorias)


def listar_produtos_ativos(categoria=None, busca=None):
    """Busca os produtos ativos, com filtro opcional por categoria e nome."""
    filtro = {"ativo": True}

    if categoria:
        filtro["categoria"] = categoria

    if busca:
        filtro["nome"] = {"$regex": re.escape(busca), "$options": "i"}

    produtos = colecao_produtos.find(filtro).sort([("destaque", -1), ("nome", 1)])
    return [_preparar(produto) for produto in produtos]


def buscar_produto(id_produto):
    """Busca um produto ATIVO pelo id. Devolve None se não existir."""
    if not ObjectId.is_valid(id_produto):
        return None
    produto = colecao_produtos.find_one({"_id": ObjectId(id_produto), "ativo": True})
    return _preparar(produto) if produto else None


def buscar_produtos_por_ids(ids):
    """Busca vários produtos ativos de uma vez, mantendo a ordem da lista de ids."""
    ids_validos = [i for i in ids if ObjectId.is_valid(i)]
    documentos = colecao_produtos.find(
        {"_id": {"$in": [ObjectId(i) for i in ids_validos]}, "ativo": True}
    )
    por_id = {str(doc["_id"]): doc for doc in documentos}
    return [_preparar(por_id[i]) for i in ids_validos if i in por_id]


# ---------- Administração (inclui produtos inativos) ----------

def obter_resumo():
    """Números do painel administrativo."""
    return {
        "total": colecao_produtos.count_documents({}),
        "ativos": colecao_produtos.count_documents({"ativo": True}),
        "inativos": colecao_produtos.count_documents({"ativo": False}),
    }


def listar_todos(busca=None):
    """Lista TODOS os produtos (ativos e inativos), em ordem alfabética."""
    filtro = {}
    if busca:
        filtro["nome"] = {"$regex": re.escape(busca), "$options": "i"}
    produtos = colecao_produtos.find(filtro).sort("nome", 1)
    return [_preparar(produto) for produto in produtos]


def buscar_produto_admin(id_produto):
    """Busca um produto pelo id, esteja ele ativo ou não."""
    if not ObjectId.is_valid(id_produto):
        return None
    produto = colecao_produtos.find_one({"_id": ObjectId(id_produto)})
    return _preparar(produto) if produto else None


def cadastrar_produto(dados):
    """Grava um novo produto no MongoDB e devolve o id criado."""
    produto = {
        "sku": "ADM-" + uuid.uuid4().hex[:8].upper(),  # código único gerado pelo sistema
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


def atualizar_produto(id_produto, dados):
    """
    Atualiza só os campos do formulário. Os demais campos do documento
    (sku, especificacoes, preco_antigo...) são preservados.
    """
    resultado = colecao_produtos.update_one(
        {"_id": ObjectId(id_produto)},
        {"$set": {
            "nome": dados["nome"],
            "descricao": dados["descricao"],
            "preco": dados["preco"],
            "categoria": dados["categoria"],
            "marca": dados["marca"],
            "imagem": dados["imagem"],
            "estoque": dados["estoque"],
            "ativo": dados["ativo"],
        }},
    )
    return resultado.matched_count > 0


def alternar_ativo(id_produto):
    """Ativa ou desativa o produto. Devolve o novo estado, ou None se não existir."""
    produto = buscar_produto_admin(id_produto)
    if not produto:
        return None

    novo_estado = not produto.get("ativo", False)
    colecao_produtos.update_one({"_id": produto["_id"]}, {"$set": {"ativo": novo_estado}})
    return novo_estado


def excluir_produto(id_produto):
    """Remove o produto do MongoDB. Devolve True se removeu."""
    if not ObjectId.is_valid(id_produto):
        return False
    return colecao_produtos.delete_one({"_id": ObjectId(id_produto)}).deleted_count > 0