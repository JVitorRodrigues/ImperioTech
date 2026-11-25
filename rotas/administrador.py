from flask import Blueprint, flash, redirect, render_template, request, url_for

from servicos import servico_produtos
from servicos.servico_autenticacao import exigir_admin

administrador_bp = Blueprint("administrador", __name__, url_prefix="/admin")


def _ler_formulario():
    """Lê e valida o formulário de produto. Devolve (dados, mensagem_de_erro)."""
    nome = request.form.get("nome", "").strip()
    categoria = request.form.get("categoria", "").strip()

    # O preço aceita vírgula: 3500,50
    try:
        preco = float(request.form.get("preco", "").replace(",", "."))
        estoque = int(request.form.get("estoque") or 0)
    except ValueError:
        return None, "Preço ou estoque inválido."

    if not nome or not categoria or preco <= 0 or estoque < 0:
        return None, "Preencha nome, categoria e um preço maior que zero."

    return {
        "nome": nome,
        "descricao": request.form.get("descricao", "").strip(),
        "preco": preco,
        "categoria": categoria,
        "marca": request.form.get("marca", "").strip(),
        "imagem": request.form.get("imagem", "").strip(),
        "estoque": estoque,
        "ativo": request.form.get("ativo") == "on",
    }, None


@administrador_bp.route("/")
@exigir_admin
def painel():
    return render_template("painel.html", resumo=servico_produtos.obter_resumo())


@administrador_bp.route("/produtos")
@exigir_admin
def gerenciar_produtos():
    busca = request.args.get("q", "").strip()
    produtos = servico_produtos.listar_todos(busca or None)
    return render_template("gerenciamento_produtos.html", produtos=produtos, busca=busca)


@administrador_bp.route("/produtos/novo", methods=["GET", "POST"])
@exigir_admin
def novo_produto():
    if request.method == "POST":
        dados, erro = _ler_formulario()
        if erro:
            flash(erro, "danger")
            return redirect(url_for("administrador.novo_produto"))

        servico_produtos.cadastrar_produto(dados)
        flash(f"Produto '{dados['nome']}' cadastrado com sucesso!", "success")
        # Vai direto ao catálogo, já filtrado pelo nome do produto novo
        return redirect(url_for("produtos.catalogo", q=dados["nome"]))

    return render_template(
        "cadastro_produto.html",
        produto=None,
        categorias=servico_produtos.listar_categorias(),
    )


@administrador_bp.route("/produtos/<id_produto>/editar", methods=["GET", "POST"])
@exigir_admin
def editar_produto(id_produto):
    produto = servico_produtos.buscar_produto_admin(id_produto)
    if not produto:
        flash("Produto não encontrado.", "warning")
        return redirect(url_for("administrador.gerenciar_produtos"))

    if request.method == "POST":
        dados, erro = _ler_formulario()
        if erro:
            flash(erro, "danger")
            return redirect(url_for("administrador.editar_produto", id_produto=id_produto))

        servico_produtos.atualizar_produto(id_produto, dados)
        flash(f"Produto '{dados['nome']}' atualizado!", "success")
        return redirect(url_for("administrador.gerenciar_produtos"))

    return render_template(
        "cadastro_produto.html",
        produto=produto,
        categorias=servico_produtos.listar_categorias(),
    )


@administrador_bp.route("/produtos/<id_produto>/alternar", methods=["POST"])
@exigir_admin
def alternar_produto(id_produto):
    novo_estado = servico_produtos.alternar_ativo(id_produto)
    if novo_estado is None:
        flash("Produto não encontrado.", "warning")
    else:
        flash("Produto ativado." if novo_estado else "Produto desativado.", "info")
    return redirect(url_for("administrador.gerenciar_produtos"))


@administrador_bp.route("/produtos/<id_produto>/excluir", methods=["POST"])
@exigir_admin
def excluir_produto(id_produto):
    if servico_produtos.excluir_produto(id_produto):
        flash("Produto excluído.", "info")
    else:
        flash("Produto não encontrado.", "warning")
    return redirect(url_for("administrador.gerenciar_produtos"))