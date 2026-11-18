import uuid

from flask import Blueprint, abort, render_template, request, session

from servicos.servico_cache import listar_recentes, registrar_visualizacao
from servicos.servico_produtos import (
    buscar_produto,
    buscar_produtos_por_ids,
    listar_categorias,
    listar_produtos_ativos,
)

produtos_bp = Blueprint("produtos", __name__)


def _id_visitante():
    """Identifica cada visitante com um código guardado no cookie de sessão."""
    if "id_visitante" not in session:
        session["id_visitante"] = uuid.uuid4().hex
    session.permanent = True
    return session["id_visitante"]


@produtos_bp.route("/")
def catalogo():
    categoria = request.args.get("categoria", "").strip()
    busca = request.args.get("q", "").strip()

    produtos = listar_produtos_ativos(categoria or None, busca or None)

    # O histórico (vindo do Redis) só aparece no catálogo sem filtros
    recentes = []
    if not categoria and not busca:
        recentes = buscar_produtos_por_ids(listar_recentes(_id_visitante()))

    return render_template(
        "catalogo.html",
        produtos=produtos,
        categorias=listar_categorias(),
        categoria_atual=categoria,
        busca=busca,
        recentes=recentes,
    )


@produtos_bp.route("/produto/<id_produto>")
def detalhe(id_produto):
    produto = buscar_produto(id_produto)
    if not produto:
        abort(404)

    id_visitante = _id_visitante()

    # Lê o histórico ANTES de registrar este produto, para não repeti-lo na lista
    ids_recentes = [i for i in listar_recentes(id_visitante) if i != id_produto]
    recentes = buscar_produtos_por_ids(ids_recentes)

    registrar_visualizacao(id_visitante, id_produto)  # grava no Redis

    return render_template("produto.html", produto=produto, recentes=recentes)
