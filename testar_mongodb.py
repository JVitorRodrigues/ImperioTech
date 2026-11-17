from configuracoes.mongodb import colecao_produtos, testar_conexao

if testar_conexao():
    print("Conexão com MongoDB realizada com sucesso!")

    produto = {
        "nome": "Notebook Lenovo",
        "descricao": "Notebook com tela de 15 polegadas",
        "preco": 3500.00,
        "categoria": "Eletrônicos",
        "imagem": "",
        "estoque": 10,
        "ativo": True,
    }

    resultado = colecao_produtos.insert_one(produto)
    print("Produto cadastrado! Identificador:", resultado.inserted_id)

    encontrado = colecao_produtos.find_one({"_id": resultado.inserted_id})
    print("Produto recuperado:", encontrado["nome"], "- R$", encontrado["preco"])
    