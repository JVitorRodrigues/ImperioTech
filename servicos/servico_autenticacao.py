from functools import wraps

from flask import flash, redirect, session, url_for

from configuracoes.supabase import supabase


def entrar(email, senha):
    """Faz login no Supabase e confere se o usuário é administrador."""
    resposta = supabase.auth.sign_in_with_password({"email": email, "password": senha})
    id_usuario = resposta.user.id

    administrador = (
        supabase.table("administradores")
        .select("id_usuario")
        .eq("id_usuario", id_usuario)
        .execute()
    )

    if not administrador.data:
        supabase.auth.sign_out()
        raise PermissionError("Usuário sem permissão de administrador.")

    return resposta.user.email


def exigir_admin(funcao):
    """Protege uma rota: só entra quem fez login como administrador."""

    @wraps(funcao)
    def verificar(*args, **kwargs):
        if not session.get("email_admin"):
            flash("Faça login para acessar o painel.", "warning")
            return redirect(url_for("autenticacao.login"))
        return funcao(*args, **kwargs)

    return verificar