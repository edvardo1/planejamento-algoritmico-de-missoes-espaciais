import json
from aquisicao import carregar_dados_api, carregar_dados_corpo
from tabelahash import TabelaHash
from trie import Trie
from huffman import huffman

def mostrar_arvore(no, nivel=0):
    if no is None:
        return

    if no.char is not None:
        print("  " * nivel + repr(no.char) +
              " (" + str(no.freq) + ")")
    else:
        print("  " * nivel + "* (" + str(no.freq) + ")")

    mostrar_arvore(no.esq, nivel + 1)
    mostrar_arvore(no.dir, nivel + 1)


def mostrar_huffman(texto):
    resultado = huffman(texto)

    assert sum(resultado["frequencias"].values()) == len(texto)

    assert sum(
        resultado["frequencias"][c] * len(codigo)
        for c, codigo in resultado["codigos"].items()
    ) == resultado["bits_comprimidos"]

    print("\nfrequencias")

    for char, freq in sorted(
        resultado["frequencias"].items(),
        key=lambda item: item[1],
        reverse=True
    ):
        print(repr(char), ":", freq)

    print("\narvore de huffman")
    mostrar_arvore(resultado["arvore"])

    print("\n=== codigos ===")

    for char, codigo in sorted(resultado["codigos"].items()):
        print(repr(char), ":", codigo)

    print("\ncompressao")
    print("bits originais:", resultado["bits_originais"])
    print("bits codificados:", resultado["bits_comprimidos"])

    if resultado["bits_originais"] > 0:
        percentual = resultado["razao"] * 100
        economia = (1 - resultado["razao"]) * 100

        print("tamanho relativo: {:.2f}%".format(percentual))
        print("reducao teorica: {:.2f}%".format(economia))

    print("\ntexto codificado:")
    print(
        resultado["codificado"][:200] + "..."
        if len(resultado["codificado"]) > 200
        else resultado["codificado"]
    )

    print("(mostrando no maximo 200 bits)")

    return resultado


print("carregando dados")
corpos = carregar_dados_api()

trie = Trie()

tabela_hash = TabelaHash(max(1, 2 * len(corpos) + 1))

for corpo in corpos:
    trie.insert(corpo["name"], corpo)
    tabela_hash.inserir(corpo["name"], corpo)


def listar_corpos():
    for corpo in corpos:
        print(corpo["name"])


def pesquisar_corpo():
    nome = input("nome do corpo: ")
    corpo = tabela_hash.buscar(nome)

    if corpo:
        print("nome:", corpo["name"])
        print("url:", corpo["rel"])
    else:
        print("corpo nao encontrado.")


def detalhes_corpo():
    nome = input("Nome do corpo: ")
    resultados = trie.comeca_com(nome)

    exatos = [
        corpo for corpo in resultados
        if corpo["name"].lower() == nome.lower()
    ]

    if not exatos:
        print("Corpo nao encontrado.")
        return

    corpo = carregar_dados_corpo(exatos[0]["rel"])

    print("{")
    for atributo, valor in corpo.items():
        print("  " + atributo + ":", valor)
    print("}")


def filtrar_tipo():
    tipo = input("tipo de corpo (Planet, Moon, Asteroid...): ").strip().lower()
    encontrados = 0

    for corpo in corpos:
        if corpo.get("bodyType", "").lower() == tipo:
            print(corpo["name"])
            encontrados += 1

    print("total encontrados:", encontrados)


def comprimir_corpo():
    nome = input("nome do corpo: ")
    corpo = tabela_hash.buscar(nome)

    if corpo is None:
        print("corpo nao encontrado.")
        return

    detalhes = carregar_dados_corpo(corpo["rel"])

    texto = json.dumps(
        detalhes,
        ensure_ascii=False,
        separators=(",", ":")
    )

    mostrar_huffman(texto)


def mostrar_estatisticas():
    print("\n=== Trie ===")
    print("nos visitados na ultima operacao:", trie.nos_visitados)

    print("\n=== Tabela Hash ===")
    print("elementos armazenados:", tabela_hash.quantidade)
    print("capacidade:", tabela_hash.capacidade)
    print("colisoes durante carregamento:", tabela_hash.colisoes)
    print("fator de carga: {:.4f}".format(tabela_hash.fator_carga()))


def main():
    while True:
        print("l. listar corpos")
        print("p. pesquisar por nome exato")
        print("i. pesquisar por prefixo")
        print("d. ver detalhes de um corpo")
        print("f. filtrar por tipo")
        print("h. comprimir dados com Huffman")
        print("e. estatisticas das estruturas")
        print("q. sair")

        i = input("> ").lower()

        if i == "q":
            break

        elif i == "l":
            listar_corpos()

        elif i == "p":
            pesquisar_corpo()

        elif i == "i":
            prefixo = input("prefixo: ")
            resultados = trie.comeca_com(prefixo)

            if resultados:
                for corpo in resultados:
                    print(corpo["name"])
            else:
                print("nenhum corpo encontrado.")

            print("nos visitados:", trie.nos_visitados)

        elif i == "d":
            detalhes_corpo()

        elif i == "f":
            filtrar_tipo()

        elif i == "h":
            comprimir_corpo()

        elif i == "e":
            mostrar_estatisticas()


if __name__ == "__main__":
    main()
