import json
import math
import networkx as nx
from datetime import datetime, timezone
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
    nome = input("nome do corpo: ")
    corpo = tabela_hash.buscar(nome)

    if corpo is None:
        print("corpo nao encontrado.")
        return

    detalhes = carregar_dados_corpo(corpo["rel"])

    print("{")
    for atributo, valor in detalhes.items():
        print("  " + atributo + ":", valor)
    print("}")


def filtrar_tipo():
    tipo = input("tipo de corpo (planet, moon, asteroid...): ").strip().lower()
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
    print("\n=== trie ===")
    print("nos visitados na ultima operacao:", trie.nos_visitados)

    print("\n=== tabela hash ===")
    print("elementos armazenados:", tabela_hash.quantidade)
    print("capacidade:", tabela_hash.capacidade)
    print("colisoes durante carregamento:", tabela_hash.colisoes)
    print("fator de carga: {:.4f}".format(tabela_hash.fator_carga()))

    print("\n=== arvore b ===")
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

    print("\npeso total:", peso_total, "kg")
    print("capacidade:", capacidade, "kg")
    print("valor total:", valor_total)


grafo = None
agm = None


def criar_grafo():
    global grafo

    print("\n=== criar grafo ===")
    print("1. direcionado")
    print("2. nao direcionado")

    opcao = input("> ")

    if opcao == "1":
        novo_grafo = nx.DiGraph()
    elif opcao == "2":
        novo_grafo = nx.Graph()
    else:
        print("opcao invalida.")
        return

    print("\ndigite os nomes dos corpos que deseja adicionar.")
    print("deixe vazio para terminar.")
    print("digite 'listar' para ver os corpos disponiveis.\n")

    while True:
        nome = input("corpo: ").strip()

        if not nome:
            break

        if nome.lower() == "listar":
            listar_corpos()
            continue

        corpo = tabela_hash.buscar(nome)

        if corpo is None:
            print("corpo nao encontrado.")
            continue

        if novo_grafo.has_node(corpo["name"]):
            print("corpo ja adicionado.")
            continue

        novo_grafo.add_node(corpo["name"])
        print("adicionado:", corpo["name"])

    if len(novo_grafo.nodes) == 0:
        print("nenhum corpo foi adicionado.")
        return

    grafo = novo_grafo
    print("\ngrafo criado com", len(grafo.nodes), "vertices.")


def adicionar_conexao():
    if grafo is None:
        print("crie um grafo primeiro.")
        return

    origem = input("origem: ").strip()
    destino = input("destino: ").strip()

    if origem not in grafo:
        print("vertice de origem nao encontrado no grafo.")
        return

    if destino not in grafo:
        print("vertice de destino nao encontrado no grafo.")
        return

    try:
        peso = float(input("custo da conexao: "))
        capacidade = float(input("capacidade da conexao: "))
    except ValueError:
        print("informe valores numericos validos.")
        return

    if peso < 0:
        print("o peso nao pode ser negativo.")
        return

    if capacidade < 0:
        print("a capacidade nao pode ser negativa.")
        return

    grafo.add_edge(
        origem,
        destino,
        peso=peso,
        capacidade=capacidade
    )

    print("conexao adicionada.")


def listar_vertices_grafo():
    if grafo is None:
        print("crie um grafo primeiro.")
        return

    print("\n=== corpos no grafo ===")

    for vertice in grafo.nodes:
        print(vertice)

    print("total:", len(grafo.nodes))


def listar_conexoes():
    if grafo is None:
        print("crie um grafo primeiro.")
        return

    print("\n=== conexoes ===")

    arestas = list(grafo.edges(data=True))

    if not arestas:
        print("nenhuma conexao cadastrada.")
        return

    for origem, destino, dados in arestas:
        print(
            "{} -> {} | custo: {} | capacidade: {}".format(
                origem,
                destino,
                dados["peso"],
                dados["capacidade"]
            )
        )

    print("total:", len(arestas))


def calcular_posicao_aproximada(corpo, data):
    try:
        a = float(corpo["semimajorAxis"])
        e = float(corpo["eccentricity"])
        inclinacao = math.radians(float(corpo["inclination"]))
        periodo = float(corpo["sideralOrbit"])
    except (KeyError, TypeError, ValueError):
        return None

    if a <= 0 or periodo <= 0 or e < 0 or e >= 1:
        return None

    epoca = datetime(2000, 1, 1, 12, tzinfo=timezone.utc)

    if data.tzinfo is None:
        data = data.replace(tzinfo=timezone.utc)

    dias = (data - epoca).total_seconds() / 86400

    anomalia_media = (
        2 * math.pi * dias / periodo
    ) % (2 * math.pi)

    anomalia_excentrica = anomalia_media

    for _ in range(10):
        anomalia_excentrica -= (
            anomalia_excentrica
            - e * math.sin(anomalia_excentrica)
            - anomalia_media
        ) / (
            1 - e * math.cos(anomalia_excentrica)
        )

    x = a * (math.cos(anomalia_excentrica) - e)
    y = (
        a
        * math.sqrt(1 - e ** 2)
        * math.sin(anomalia_excentrica)
    )

    return (
        x,
        y * math.cos(inclinacao),
        y * math.sin(inclinacao)
    )


def calcular_distancia(ponto_a, ponto_b):
    return math.sqrt(
        (ponto_a[0] - ponto_b[0]) ** 2 +
        (ponto_a[1] - ponto_b[1]) ** 2 +
        (ponto_a[2] - ponto_b[2]) ** 2
    )


def ordenacao_kahn():
    global grafo

    if grafo is None:
        print("crie um grafo primeiro.")
        return

    if not grafo.is_directed():
        print("kahn requer um grafo direcionado.")
        return

    try:
        ordem = list(nx.topological_sort(grafo))
    except nx.NetworkXUnfeasible:
        print("o grafo possui ciclos. ordenacao impossivel.")
        return

    print("\n=== ordenacao topologica (kahn) ===")

    for i, vertice in enumerate(ordem, 1):
        print("{}. {}".format(i, vertice))

    resposta = input("\ndeseja reescrever o grafo nessa ordem? (s/n): ").strip().lower()

    if resposta == "s":
        novo_grafo = nx.DiGraph()
        novo_grafo.add_nodes_from(grafo.nodes(data=True))

        for origem, destino, dados in grafo.edges(data=True):
            novo_grafo.add_edge(origem, destino, **dados)

        grafo = novo_grafo
        print("grafo reescrito.")
    else:
        print("grafo mantido sem alteracoes.")


def fluxo_maximo():
    if grafo is None:
        print("crie um grafo primeiro.")
        return

    if not grafo.is_directed():
        print("fluxo maximo requer um grafo direcionado.")
        return

    origem = input("corpo de origem: ").strip()
    destino = input("corpo de destino: ").strip()

    if origem not in grafo or destino not in grafo:
        print("corpo nao encontrado no grafo.")
        return

    if origem == destino:
        print("origem e destino devem ser diferentes.")
        return

    for _, _, dados in grafo.edges(data=True):
        if "capacidade" not in dados:
            print("todas as conexoes precisam ter uma capacidade.")
            return

    try:
        valor, fluxos = nx.maximum_flow(
            grafo,
            origem,
            destino,
            capacity="capacidade",
            flow_func=nx.algorithms.flow.edmonds_karp
        )

    except nx.NetworkXError as erro:
        print("erro ao calcular fluxo:", erro)
        return

    print("\n=== fluxo maximo (edmonds-karp) ===")
    print("fluxo maximo:", valor)

    print("\nfluxos pelas conexoes:")

    for u, v in grafo.edges:
        fluxo = fluxos[u][v]

        if fluxo > 0:
            print("{} -> {}: {}".format(u, v, fluxo))


def buscar_caminho_a_estrela():
    if grafo is None:
        print("crie um grafo primeiro.")
        return

    origem = input("corpo de origem: ").strip()
    destino = input("corpo de destino: ").strip()

    if origem not in grafo or destino not in grafo:
        print("corpo nao encontrado no grafo.")
        return

    if origem == destino:
        print("origem e destino sao iguais.")
        return

    for _, _, dados in grafo.edges(data=True):
        if "peso" not in dados or dados["peso"] < 0:
            print("todas as conexoes precisam ter um peso nao negativo.")
            return

    data = datetime.now(timezone.utc)
    posicoes = {}

    for nome in grafo.nodes:
        corpo = tabela_hash.buscar(nome)

        if corpo is None:
            print("nao foi possivel encontrar os dados de:", nome)
            return

        detalhes = carregar_dados_corpo(corpo["rel"])
        posicao = calcular_posicao_aproximada(detalhes, data)

        if posicao is None:
            print("nao foi possivel calcular a posicao de:", nome)
            return

        posicoes[nome] = posicao

    def heuristica(atual, objetivo):
        return calcular_distancia(
            posicoes[atual],
            posicoes[objetivo]
        )

    try:
        caminho = nx.astar_path(
            grafo,
            origem,
            destino,
            heuristic=heuristica,
            weight="peso"
        )

    except nx.NetworkXNoPath:
        print("nao existe caminho entre esses corpos.")
        return

    custo = nx.path_weight(grafo, caminho, weight="peso")

    print("\n=== caminho minimo (a*) ===")

    for i, corpo in enumerate(caminho):
        print("{}. {}".format(i + 1, corpo))

    print("\ncusto total: {:.2f} km".format(custo))


def analisar_estrutura_rede():
    if grafo is None:
        print("crie um grafo primeiro.")
        return

    if len(grafo) == 0:
        print("o grafo esta vazio.")
        return

    isolados = [v for v in grafo.nodes if grafo.degree(v) == 0]

    print("\nanalise da estrutura da rede")
    print("vertices:", grafo.number_of_nodes())
    print("arestas:", grafo.number_of_edges())

    if grafo.is_directed():
        print("conectividade nao avaliada para grafos direcionados")
    else:
        componentes = list(nx.connected_components(grafo))
        conexo = nx.is_connected(grafo)

        print("componentes conexos:", len(componentes))
        print("rede conexa:", "sim" if conexo else "nao")

    print("vertices isolados:", len(isolados))

    if isolados:
        print("isolados:", ", ".join(isolados))


def gerar_agm():
    global grafo

    if grafo is None:
        print("crie um grafo primeiro.")
        return

    if grafo.is_directed():
        print("kruskal requer um grafo nao direcionado.")
        return

    if len(grafo.nodes) == 0:
        print("grafo vazio.")
        return

    agm = nx.minimum_spanning_tree(
        grafo,
        weight="peso",
        algorithm="kruskal"
    )

    direcionado = nx.DiGraph()
    direcionado.add_nodes_from(agm.nodes(data=True))

    for origem, destino, dados in agm.edges(data=True):
        direcionado.add_edge(origem, destino, **dados)

    grafo = direcionado

    print("\n=== arvore geradora minima ===")

    for origem, destino, dados in grafo.edges(data=True):
        print("{} -> {} | custo: {:.2f} km".format(
            origem, destino, dados["peso"]
        ))

    custo_total = sum(
        dados["peso"]
        for _, _, dados in grafo.edges(data=True)
    )

    print("\ncusto total: {:.2f} km".format(custo_total))

    if nx.is_connected(agm):
        print("arvore geradora minima encontrada.")
    else:
        print("grafo desconexo: floresta geradora minima encontrada.")


def conectar_por_distancia():
    if grafo is None:
        print("crie um grafo primeiro.")
        return

    if grafo.is_directed():
        print("a conexao automatica por distancia requer um grafo nao direcionado.")
        return

    try:
        limite = float(input("distancia maxima (km): "))
        minimo = int(input("numero minimo de conexoes por corpo: "))
    except ValueError:
        print("informe valores validos.")
        return

    if limite < 0 or minimo < 0:
        print("informe valores positivos.")
        return

    data = datetime.now(timezone.utc)
    coordenadas = {}

    print("\ncalculando posicoes dos corpos...")

    for nome in grafo.nodes:
        corpo = tabela_hash.buscar(nome)

        if corpo is None:
            continue

        try:
            detalhes = carregar_dados_corpo(corpo["rel"])
            posicao = calcular_posicao_aproximada(detalhes, data)
        except Exception as erro:
            print("erro ao obter dados de", nome, ":", erro)
            continue

        if posicao is None:
            print("dados orbitais indisponiveis para:", nome)
            continue

        coordenadas[nome] = posicao

    vertices = list(coordenadas.keys())
    distancias = []

    for i in range(len(vertices)):
        for j in range(i + 1, len(vertices)):
            origem = vertices[i]
            destino = vertices[j]

            distancia = calcular_distancia(
                coordenadas[origem],
                coordenadas[destino]
            )

            if distancia <= limite:
                if not grafo.has_edge(origem, destino):
                    distancias.append((distancia, origem, destino))

    distancias.sort()

    quantidade = {
        vertice: grafo.degree(vertice)
        for vertice in vertices
    }

    adicionadas = 0

    print("\nadicionando conexoes...")

    for distancia, origem, destino in distancias:
        if (
            quantidade[origem] >= minimo
            and quantidade[destino] >= minimo
        ):
            continue

        if grafo.has_edge(origem, destino):
            continue

        grafo.add_edge(
            origem,
            destino,
            peso=distancia,
            capacidade=1
        )

        quantidade[origem] += 1
        quantidade[destino] += 1
        adicionadas += 1

        print(
            "{} <-> {} | distancia: {:.2f} km".format(
                origem, destino, distancia
            )
        )

    def encontrar_componentes():
        visitados = set()
        componentes = []

        for vertice in vertices:
            if vertice in visitados:
                continue

            componente = set()
            pilha = [vertice]
            visitados.add(vertice)

            while pilha:
                atual = pilha.pop()
                componente.add(atual)

                for vizinho in grafo.neighbors(atual):
                    if vizinho in coordenadas and vizinho not in visitados:
                        visitados.add(vizinho)
                        pilha.append(vizinho)

            componentes.append(componente)

        return componentes

    for distancia, origem, destino in distancias:
        componentes = encontrar_componentes()

        componente_origem = next(
            (c for c in componentes if origem in c),
            None
        )

        componente_destino = next(
            (c for c in componentes if destino in c),
            None
        )

        if componente_origem is componente_destino:
            continue

        if grafo.has_edge(origem, destino):
            continue

        grafo.add_edge(
            origem,
            destino,
            peso=distancia,
            capacidade=1
        )

        quantidade[origem] += 1
        quantidade[destino] += 1
        adicionadas += 1

        print(
            "{} <-> {} | distancia: {:.2f} km".format(
                origem, destino, distancia
            )
        )

    componentes = encontrar_componentes()

    print("\nconexoes adicionadas:", adicionadas)
    print("corpos com posicao calculada:", len(coordenadas))
    print("componentes encontrados:", len(componentes))

    if len(componentes) == 1:
        print("grafo conexo.")
    else:
        print("nao foi possivel conectar todos os corpos.")
        print("alguns corpos podem estar alem da distancia maxima.")

    print("\nconexoes por corpo:")

    for vertice, quantidade_conexoes in quantidade.items():
        print("{}: {}".format(vertice, quantidade_conexoes))


def buscar_caminho_minimo():
    if grafo is None:
        print("crie um grafo primeiro.")
        return

    origem = input("corpo de origem: ")
    destino = input("corpo de destino: ")

    try:
        caminho = nx.dijkstra_path(
            grafo,
            origem,
            destino,
            weight="peso"
        )

        custo = nx.dijkstra_path_length(
            grafo,
            origem,
            destino,
            weight="peso"
        )

    except (nx.NodeNotFound, nx.NetworkXNoPath):
        print("caminho nao encontrado.")
        return

    print("\ncaminho encontrado:")
    print(" -> ".join(caminho))
    print("custo total: {:.2f} km".format(custo))


def menu_grafos():
    while True:
        print("\n=== planejamento de missoes ===")
        print("1. criar grafo")
        print("2. adicionar conexao")
        print("3. conectar automaticamente por distancia")
        print("4. listar corpos do grafo")
        print("5. listar conexoes")
        print("6. buscar caminho minimo (dijkstra)")
        print("7. gerar arvore geradora minima (kruskal)")
        print("8. ordenacao topologica e deteccao de ciclos (kahn)")
        print("9. calcular fluxo maximo (edmonds-karp)")
        print("10. buscar caminho com a*")
        print("11. analisar estrutura da rede")
        print("0. voltar")

        opcao = input("> ")

        if opcao == "0":
            break
        elif opcao == "1":
            criar_grafo()
        elif opcao == "2":
            adicionar_conexao()
        elif opcao == "3":
            conectar_por_distancia()
        elif opcao == "4":
            listar_vertices_grafo()
        elif opcao == "5":
            listar_conexoes()
        elif opcao == "6":
            buscar_caminho_minimo()
        elif opcao == "7":
            gerar_agm()
        elif opcao == "8":
            ordenacao_kahn()
        elif opcao == "9":
            fluxo_maximo()
        elif opcao == "10":
            buscar_caminho_a_estrela()
        elif opcao == "11":
            analisar_estrutura_rede()
        else:
            print("opcao invalida.")


def main():
    while True:
        print("\nl. listar corpos")
        print("p. pesquisar por nome exato")
        print("i. pesquisar por prefixo")
        print("d. ver detalhes de um corpo")
        print("f. filtrar por tipo")
        print("r. pesquisar por intervalo de raio")
        print("h. comprimir dados com huffman")
        print("e. estatisticas das estruturas")
        print("m. planejar coleta de minerios")
        print("g. planejamento de missoes")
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

        elif i == "g":
            menu_grafos()


if __name__ == "__main__":
    main()
