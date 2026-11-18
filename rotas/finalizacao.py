from flask import Blueprint, flash, redirect, url_for

from servicos import servico_carrinho
from servicos.servico_whatsapp import gerar_link

finalizacao_bp = Blueprint("finalizacao", __name__, url_prefix="/finalizar")


@finalizacao_bp.route("/")
def finalizar():
    # Recalcula tudo no servidor com os preços e o estoque atuais do MongoDB
    itens, total = servico_carrinho.detalhar()

    if not itens:
        flash("Seu carrinho está vazio.", "warning")
        return redirect(url_for("carrinho.ver"))

    link = gerar_link(itens, total)

    if not link:
        flash("O número do WhatsApp da loja não está configurado.", "danger")
        return redirect(url_for("carrinho.ver"))

    return redirect(link)