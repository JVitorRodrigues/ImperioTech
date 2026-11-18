import os

from dotenv import load_dotenv
from flask import Flask

load_dotenv()

app = Flask(
    __name__,
    template_folder="paginas",
    static_folder="arquivos_estaticos",
)
app.secret_key = os.getenv("SECRET_KEY", "chave-de-desenvolvimento")

from servicos.servico_carrinho import quantidade_total


@app.context_processor
def variaveis_globais():
    """Disponível em todas as páginas: nome da loja e itens no carrinho."""
    return {
        "nome_loja": os.getenv("NOME_LOJA", "Loja"),
        "itens_no_carrinho": quantidade_total(),
    }


@app.template_filter("moeda")
def formatar_moeda(valor):
    """3500.0 -> R$ 3.500,00"""
    texto = f"{float(valor):,.2f}"
    return "R$ " + texto.replace(",", "X").replace(".", ",").replace("X", ".")


from rotas.administrador import administrador_bp
from rotas.autenticacao import autenticacao_bp
from rotas.carrinho import carrinho_bp
from rotas.finalizacao import finalizacao_bp
from rotas.produtos import produtos_bp

app.register_blueprint(produtos_bp)
app.register_blueprint(autenticacao_bp)
app.register_blueprint(administrador_bp)
app.register_blueprint(carrinho_bp)
app.register_blueprint(finalizacao_bp)


if __name__ == "__main__":
    app.run(debug=True)