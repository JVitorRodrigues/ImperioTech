from getpass import getpass
from configuracoes.supabase import supabase

email = input("E-mail do administrador: ")
senha = getpass("Senha (não aparece enquanto digita): ")

try:
    resposta = supabase.auth.sign_in_with_password({
        "email": email,
        "password": senha,
    })
    print("✅ Login realizado com sucesso!")
    print("   Usuário:", resposta.user.email)

    administradores = (
        supabase.table("administradores").select("id_usuario").execute()
    )

    if administradores.data:
        print("✅ Permissão: este usuário É administrador.")
    else:
        print("❌ Permissão: login ok, mas o usuário NÃO está em administradores.")

except Exception as erro:
    print("❌ Erro:", erro)