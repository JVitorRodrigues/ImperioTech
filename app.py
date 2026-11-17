import os
from flask import Flask
from dotenv import load_dotenv

load_dotenv()

app = Flask(
    __name__,
    template_folder="paginas",
    static_folder="arquivos_estaticos",
)
app.secret_key = os.getenv("SECRET_KEY", "chave-de-desenvolvimento")


@app.context_processor
def variaveis_globais():
    """Deixa o nome da loja disponível em todas as páginas."""
    return {"nome_loja": os.getenv("NOME_LOJA", "Loja")}


@app.template_filter("moeda")
def formatar_moeda(valor):
    """3500.0 -> R$ 3.500,00"""
    texto = f"{float(valor):,.2f}"
    return "R$ " + texto.replace(",", "X").replace(".", ",").replace("X", ".")


from rotas.produtos import produtos_bp

app.register_blueprint(produtos_bp)


if __name__ == "__main__":
    app.run(debug=True)