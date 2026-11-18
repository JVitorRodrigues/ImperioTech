from flask import Blueprint, flash, redirect, render_template, request, url_for

from servicos.servico_autenticacao import exigir_admin
from servicos.servico_produtos import cadastrar_produto, listar_categorias

administrador_bp = Blueprint("administrador", __name__, url_prefix="/admin")


@administrador_bp.route("/")
@exigir_admin
def painel():
    return render_template("painel.html")


@administrador_bp.route("/produtos/novo", methods=["GET", "POST"])
@exigir_admin
def novo_produto():
    if request.method == "POST":
        nome = request.form.get("nome", "").strip()
        categoria = request.form.get("categoria", "").strip()

        # O preço aceita vírgula: 3500,50
        try:
            preco = float(request.form.get("preco", "").replace(",", "."))
            estoque = int(request.form.get("estoque") or 0)
        except ValueError:
            flash("Preço ou estoque inválido.", "danger")
            return render_template("cadastro_produto.html", categorias=listar_categorias())

        if not nome or not categoria or preco <= 0 or estoque < 0:
            flash("Preencha nome, categoria e um preço maior que zero.", "danger")
            return render_template("cadastro_produto.html", categorias=listar_categorias())

        cadastrar_produto({
            "nome": nome,
            "descricao": request.form.get("descricao", "").strip(),
            "preco": preco,
            "categoria": categoria,
            "marca": request.form.get("marca", "").strip(),
            "imagem": request.form.get("imagem", "").strip(),
            "estoque": estoque,
            "ativo": request.form.get("ativo") == "on",
        })

        flash(f"Produto '{nome}' cadastrado com sucesso!", "success")
        # Vai direto ao catálogo, já filtrado pelo nome do produto novo
        return redirect(url_for("produtos.catalogo", q=nome))

    return render_template("cadastro_produto.html", categorias=listar_categorias())