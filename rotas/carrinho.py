from flask import Blueprint, flash, redirect, render_template, request, url_for

from servicos import servico_carrinho

carrinho_bp = Blueprint("carrinho", __name__, url_prefix="/carrinho")


@carrinho_bp.route("/")
def ver():
    itens, total = servico_carrinho.detalhar()
    return render_template("carrinho.html", itens=itens, total=total)


@carrinho_bp.route("/adicionar/<id_produto>", methods=["POST"])
def adicionar(id_produto):
    deu_certo, mensagem = servico_carrinho.adicionar(id_produto)
    flash(mensagem, "success" if deu_certo else "warning")
    return redirect(url_for("carrinho.ver" if deu_certo else "produtos.detalhe",
                            **({} if deu_certo else {"id_produto": id_produto})))


@carrinho_bp.route("/alterar/<id_produto>", methods=["POST"])
def alterar(id_produto):
    mudanca = 1 if request.form.get("acao") == "mais" else -1
    deu_certo, mensagem = servico_carrinho.alterar(id_produto, mudanca)
    if mensagem:
        flash(mensagem, "info" if deu_certo else "warning")
    return redirect(url_for("carrinho.ver"))


@carrinho_bp.route("/remover/<id_produto>", methods=["POST"])
def remover(id_produto):
    servico_carrinho.remover(id_produto)
    flash("Item removido do carrinho.", "info")
    return redirect(url_for("carrinho.ver"))


@carrinho_bp.route("/limpar", methods=["POST"])
def limpar():
    servico_carrinho.limpar()
    flash("Carrinho esvaziado.", "info")
    return redirect(url_for("carrinho.ver"))