import json
from aquisicao import carregar_dados_api, carregar_dados_corpo
from tabelahash import TabelaHash
from trie import Trie
from arvore_b import ArvoreB
from huffman import huffman
from mineracao import gerar_deposito, gerar_itens, mochila_01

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
arvore_b = ArvoreB(grau_minimo=3)

for corpo in corpos:
    trie.insert(corpo["name"], corpo)
    tabela_hash.inserir(corpo["name"], corpo)

    raio = corpo.get("meanRadius")

    if raio is not None:
        arvore_b.inserir(raio, corpo)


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
    corpo = tabela_hash.buscar(nome)

    if corpo is None:
        print("Corpo nao encontrado.")
        return

    detalhes = carregar_dados_corpo(corpo["rel"])

    print("{")
    for atributo, valor in detalhes.items():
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


def pesquisar_intervalo_raio():
    try:
        minimo = float(input("raio minimo (km): "))
        maximo = float(input("raio maximo (km): "))
    except ValueError:
        print("informe valores numericos validos.")
        return

    encontrados = arvore_b.intervalo(minimo, maximo)

    if not encontrados:
        print("nenhum corpo encontrado nesse intervalo.")
        return

    print("\ncorpos encontrados:")

    for corpo in encontrados:
        print(
            corpo["name"],
            "- raio medio:",
            corpo["meanRadius"],
            "km"
        )

    print("total encontrados:", len(encontrados))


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

    print("\n=== Arvore B ===")
    print("corpos armazenados:", arvore_b.quantidade)
    print("divisoes durante carregamento:", arvore_b.divisoes)
    print("altura final:", arvore_b.altura())
def planejar_coleta():
    try:
        capacidade = int(input("capacidade da nave (kg): "))
    except ValueError:
        print("informe uma capacidade valida.")
        return

    if capacidade < 0:
        print("a capacidade nao pode ser negativa.")
        return

    itens = gerar_itens(corpos)
    selecionados, valor_total = mochila_01(itens, capacidade)

    if not selecionados:
        print("nenhum minerio selecionado.")
        return

    peso_total = sum(item["peso"] for item in selecionados)

    print("\n=== plano de coleta ===")

    por_corpo = {}

    for item in selecionados:
        nome = item["corpo"]
        minerio = item["minerio"]

        if nome not in por_corpo:
            por_corpo[nome] = {}

        por_corpo[nome][minerio] = (
            por_corpo[nome].get(minerio, 0) + 1
        )

    for nome, deposito in por_corpo.items():
        print("\n" + nome)

        for minerio, quantidade in deposito.items():
            print("  {}: {}".format(minerio, quantidade))

    print("\n peso total:", peso_total, "kg")
    print(" capacidade:", capacidade, "kg")
    print(" valor total:", valor_total)

def main():
    while True:
        print("l. listar corpos")
        print("p. pesquisar por nome exato")
        print("i. pesquisar por prefixo")
        print("d. ver detalhes de um corpo")
        print("f. filtrar por tipo")
        print("r. pesquisar por intervalo de raio")
        print("h. comprimir dados com Huffman")
        print("e. estatisticas das estruturas")
        print("m. planejar coleta de minerios")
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

        elif i == "r":
            pesquisar_intervalo_raio()

        elif i == "h":
            comprimir_corpo()

        elif i == "e":
            mostrar_estatisticas()

        elif i == "m":
            planejar_coleta()


if __name__ == "__main__":
    main()
