from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from configuracoes.supabase import supabase
from servicos.servico_autenticacao import entrar

autenticacao_bp = Blueprint("autenticacao", __name__, url_prefix="/admin")


@autenticacao_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip()
        senha = request.form.get("senha", "")

        try:
            session["email_admin"] = entrar(email, senha)
            return redirect(url_for("administrador.painel"))
        except PermissionError:
            flash("Este usuário não tem permissão de administrador.", "danger")
        except Exception:
            flash("E-mail ou senha inválidos.", "danger")

    return render_template("login.html")


@autenticacao_bp.route("/sair")
def sair():
    session.pop("email_admin", None)
    try:
        supabase.auth.sign_out()
    except Exception:
        pass
    flash("Você saiu da conta.", "info")
    return redirect(url_for("produtos.catalogo"))