from flask import Blueprint, render_template

from servicos.servico_produtos import listar_produtos_ativos

produtos_bp = Blueprint("produtos", __name__)


@produtos_bp.route("/")
def catalogo():
    produtos = listar_produtos_ativos()
    return render_template("catalogo.html", produtos=produtos)