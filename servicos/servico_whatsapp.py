import os
from urllib.parse import quote


def _moeda(valor):
    """3500.0 -> R$ 3.500,00"""
    texto = f"{float(valor):,.2f}"
    return "R$ " + texto.replace(",", "X").replace(".", ",").replace("X", ".")


def montar_mensagem(itens, total):
    """Monta o texto do pedido no modelo definido no planejamento."""
    linhas = [
        f"{item['quantidade']}x {item['produto']['nome']} - {_moeda(item['subtotal'])}"
        for item in itens
    ]

    return (
        "Olá! Gostaria de realizar o seguinte pedido:\n\n"
        + "\n".join(linhas)
        + f"\n\nTotal: {_moeda(total)}\n\n"
        + "Aguardo confirmação. Obrigado!"
    )


def gerar_link(itens, total):
    """Gera o link https://wa.me/NUMERO?text=MENSAGEM. Devolve None se o número não estiver configurado."""
    numero = "".join(c for c in os.getenv("WHATSAPP_NUMERO", "") if c.isdigit())
    if not numero:
        return None

    mensagem = montar_mensagem(itens, total)
    # quote() transforma espaços, acentos e quebras de linha para caber na URL
    return f"https://wa.me/{numero}?text={quote(mensagem)}"