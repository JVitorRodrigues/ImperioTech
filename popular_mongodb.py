"""
Importa os produtos do arquivo dados/produtos_eletronicos.json para o MongoDB.

ATENÇÃO: este script APAGA todos os produtos que já existem na coleção
"produtos" antes de importar (inclusive o Notebook Lenovo de teste).
"""
import json
from datetime import datetime, timezone

from configuracoes.mongodb import colecao_produtos, testar_conexao

CAMINHO_ARQUIVO = "dados/produtos_eletronicos.json"


def main():
    if not testar_conexao():
        print("❌ Não foi possível conectar ao MongoDB.")
        return

    with open(CAMINHO_ARQUIVO, encoding="utf-8") as arquivo:
        produtos = json.load(arquivo)

    existentes = colecao_produtos.count_documents({})
    print(f"A coleção 'produtos' tem {existentes} documento(s).")
    print(f"Serão importados {len(produtos)} produtos do arquivo.")

    resposta = input("Apagar os existentes e importar? Digite SIM para confirmar: ")
    if resposta.strip().upper() != "SIM":
        print("Operação cancelada. Nada foi alterado.")
        return

    colecao_produtos.delete_many({})

    agora = datetime.now(timezone.utc)
    for produto in produtos:
        produto["criado_em"] = agora

    colecao_produtos.insert_many(produtos)

    # SKU não pode se repetir; busca por categoria fica mais rápida
    colecao_produtos.create_index("sku", unique=True)
    colecao_produtos.create_index("categoria")

    print(f"✅ {colecao_produtos.count_documents({})} produtos importados com sucesso!")


if __name__ == "__main__":
    main()
