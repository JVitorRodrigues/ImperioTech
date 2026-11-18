from flask import session

from servicos.servico_produtos import buscar_produto, buscar_produtos_por_ids


def _obter():
    """O carrinho fica na sessão como {id_do_produto: quantidade}."""
    return dict(session.get("carrinho", {}))


def _salvar(carrinho):
    session["carrinho"] = carrinho  # reatribuir avisa o Flask que mudou


def quantidade_total():
    """Soma das quantidades, para o número ao lado do ícone do carrinho."""
    return sum(_obter().values())


def adicionar(id_produto):
    """Soma 1 unidade. Devolve (deu_certo, mensagem)."""
    produto = buscar_produto(id_produto)
    if not produto:
        return False, "Produto não encontrado."

    carrinho = _obter()
    nova_quantidade = carrinho.get(id_produto, 0) + 1

    if nova_quantidade > produto["estoque"]:
        return False, f"Só temos {produto['estoque']} unidade(s) de {produto['nome']}."

    carrinho[id_produto] = nova_quantidade
    _salvar(carrinho)
    return True, f"{produto['nome']} adicionado ao carrinho."


def alterar(id_produto, mudanca):
    """Aumenta (+1) ou diminui (-1) a quantidade. Chegando a zero, remove."""
    carrinho = _obter()
    if id_produto not in carrinho:
        return False, "Item não está no carrinho."

    nova_quantidade = carrinho[id_produto] + mudanca

    if nova_quantidade <= 0:
        del carrinho[id_produto]
        _salvar(carrinho)
        return True, "Item removido do carrinho."

    produto = buscar_produto(id_produto)
    if not produto or nova_quantidade > produto["estoque"]:
        return False, "Quantidade acima do estoque disponível."

    carrinho[id_produto] = nova_quantidade
    _salvar(carrinho)
    return True, ""


def remover(id_produto):
    carrinho = _obter()
    carrinho.pop(id_produto, None)
    _salvar(carrinho)


def limpar():
    session.pop("carrinho", None)


def detalhar():
    """
    Monta os itens do carrinho com os dados ATUAIS do MongoDB.
    O preço nunca vem do navegador, evitando que alguém altere o valor.
    """
    carrinho = _obter()
    produtos = buscar_produtos_por_ids(list(carrinho.keys()))

    itens = []
    total = 0.0
    for produto in produtos:
        quantidade = min(carrinho[produto["id"]], produto["estoque"])
        if quantidade <= 0:
            continue  # produto sem estoque sai do carrinho
        subtotal = produto["preco"] * quantidade
        total += subtotal
        itens.append({"produto": produto, "quantidade": quantidade, "subtotal": subtotal})

    return itens, total