import io
import math
import networkx as nx
from datetime import datetime, timezone, timedelta
from contextlib import redirect_stdout
from unittest.mock import patch
from sistema import (
    corpos,
    trie,
    calcular_distancia,
    calcular_posicao_aproximada,
    huffman
)
import sistema as s


def testar_trie():
    assert corpos

    corpo = corpos[0]
    prefixo = corpo["name"][:2]

    resultados = trie.comeca_com(prefixo)

    assert resultados
    assert any(c["name"] == corpo["name"] for c in resultados)

    assert all(
        c["name"].lower().startswith(prefixo.lower())
        for c in resultados
    )

    resultados = trie.comeca_com("__prefixo_inexistente__")
    assert not resultados

    resultados = trie.comeca_com("")
    assert len(resultados) == len(corpos)

    print("OK: testes da Trie")


def testar_distancia():
    a = (0, 0, 0)
    b = (3, 4, 0)

    assert calcular_distancia(a, b) == 5
    assert calcular_distancia(a, a) == 0

    print("OK: testes de distancia")


def testar_posicao_orbital():
    epoca = datetime(2000, 1, 1, 12, tzinfo=timezone.utc)

    corpo = {
        "semimajorAxis": 100,
        "eccentricity": 0,
        "inclination": 0,
        "sideralOrbit": 365
    }

    posicao = calcular_posicao_aproximada(corpo, epoca)

    assert posicao is not None
    assert math.isclose(posicao[0], 100, abs_tol=0.0001)
    assert math.isclose(posicao[1], 0, abs_tol=0.0001)
    assert math.isclose(posicao[2], 0, abs_tol=0.0001)

    posicao_futura = calcular_posicao_aproximada(
        corpo,
        epoca + timedelta(days=365 / 4)
    )

    assert posicao_futura is not None
    assert math.isclose(posicao_futura[0], 0, abs_tol=0.1)
    assert math.isclose(posicao_futura[1], 100, abs_tol=0.1)

    assert calcular_posicao_aproximada({}, epoca) is None

    corpo_invalido = {
        "semimajorAxis": -100,
        "eccentricity": 0,
        "inclination": 0,
        "sideralOrbit": 365
    }

    assert calcular_posicao_aproximada(corpo_invalido, epoca) is None

    print("OK: testes de posicao orbital")


def testar_huffman():
    textos = [
        "abracadabra",
        "aaaaaaaaaa",
        "algoritmos e estruturas de dados"
    ]

    for texto in textos:
        resultado = huffman(texto)

        assert sum(resultado["frequencias"].values()) == len(texto)

        assert sum(
            resultado["frequencias"][c] * len(codigo)
            for c, codigo in resultado["codigos"].items()
        ) == resultado["bits_comprimidos"]

        assert len(resultado["codificado"]) == resultado["bits_comprimidos"]

        assert all(
            set(codigo).issubset({"0", "1"})
            for codigo in resultado["codigos"].values()
        )

    print("OK: testes de Huffman")


def testar_dijkstra():
    s.grafo = nx.Graph()
    s.grafo.add_weighted_edges_from([
        ("A", "B", 2),
        ("B", "C", 3),
        ("A", "C", 10)
    ], weight="peso")

    with patch("builtins.input", side_effect=["A", "C"]):
        saida = io.StringIO()

        with redirect_stdout(saida):
            s.buscar_caminho_minimo()

    assert "A -> B -> C" in saida.getvalue()
    assert "custo total: 5.00 km" in saida.getvalue()

    with patch("builtins.input", side_effect=["A", "D"]):
        saida = io.StringIO()

        with redirect_stdout(saida):
            s.buscar_caminho_minimo()

    assert "caminho nao encontrado" in saida.getvalue()

    s.grafo = nx.Graph()
    s.grafo.add_nodes_from(["A", "B", "C"])
    s.grafo.add_edge("A", "B", peso=1)

    with patch("builtins.input", side_effect=["A", "C"]):
        saida = io.StringIO()

        with redirect_stdout(saida):
            s.buscar_caminho_minimo()

    assert "caminho nao encontrado" in saida.getvalue()

    print("OK: testes de Dijkstra")


def testar_kahn():
    s.grafo = nx.DiGraph()
    s.grafo.add_edges_from([
        ("A", "B"),
        ("A", "C"),
        ("B", "D"),
        ("C", "D")
    ])

    with patch("builtins.input", return_value="n"):
        saida = io.StringIO()

        with redirect_stdout(saida):
            s.ordenacao_kahn()

    texto = saida.getvalue()

    assert "Ordenacao topologica" in texto
    assert "grafo mantido sem alteracoes" in texto

    s.grafo = nx.DiGraph()
    s.grafo.add_edges_from([
        ("A", "B"),
        ("B", "C"),
        ("C", "A")
    ])

    saida = io.StringIO()

    with redirect_stdout(saida):
        s.ordenacao_kahn()

    assert "possui ciclos" in saida.getvalue()

    s.grafo = nx.Graph()
    saida = io.StringIO()

    with redirect_stdout(saida):
        s.ordenacao_kahn()

    assert "requer um grafo direcionado" in saida.getvalue()

    print("OK: testes de Kahn")


def testar_agm():
    s.grafo = nx.Graph()
    s.grafo.add_weighted_edges_from([
        ("A", "B", 1),
        ("A", "C", 4),
        ("B", "C", 2),
        ("B", "D", 5),
        ("C", "D", 3),
        ("A", "D", 10)
    ], weight="peso")

    saida = io.StringIO()

    with redirect_stdout(saida):
        s.gerar_agm()

    assert isinstance(s.grafo, nx.DiGraph)
    assert len(s.grafo.nodes) == 4
    assert len(s.grafo.edges) == 3

    custo = sum(
        dados["peso"]
        for _, _, dados in s.grafo.edges(data=True)
    )

    assert custo == 6
    assert "arvore geradora minima encontrada" in saida.getvalue()

    s.grafo = nx.Graph()
    s.grafo.add_weighted_edges_from([
        ("A", "B", 1),
        ("C", "D", 2)
    ], weight="peso")

    saida = io.StringIO()

    with redirect_stdout(saida):
        s.gerar_agm()

    assert len(s.grafo.nodes) == 4
    assert len(s.grafo.edges) == 2

    custo = sum(
        dados["peso"]
        for _, _, dados in s.grafo.edges(data=True)
    )

    assert custo == 3
    assert "floresta geradora minima encontrada" in saida.getvalue()

    s.grafo = nx.DiGraph()
    saida = io.StringIO()

    with redirect_stdout(saida):
        s.gerar_agm()

    assert "requer um grafo nao direcionado" in saida.getvalue()

    print("OK: testes de Kruskal")


def testar_fluxo_maximo():
    s.grafo = nx.DiGraph()
    s.grafo.add_edge("S", "A", capacidade=3)
    s.grafo.add_edge("S", "B", capacidade=2)
    s.grafo.add_edge("A", "B", capacidade=1)
    s.grafo.add_edge("A", "T", capacidade=2)
    s.grafo.add_edge("B", "T", capacidade=3)

    with patch("builtins.input", side_effect=["S", "T"]):
        saida = io.StringIO()

        with redirect_stdout(saida):
            s.fluxo_maximo()

    assert "fluxo maximo: 5" in saida.getvalue()

    with patch("builtins.input", side_effect=["S", "S"]):
        saida = io.StringIO()

        with redirect_stdout(saida):
            s.fluxo_maximo()

    assert "devem ser diferentes" in saida.getvalue()

    s.grafo = nx.DiGraph()
    s.grafo.add_edge("S", "T", peso=1)

    with patch("builtins.input", side_effect=["S", "T"]):
        saida = io.StringIO()

        with redirect_stdout(saida):
            s.fluxo_maximo()

    assert "precisam ter uma capacidade" in saida.getvalue()

    s.grafo = nx.Graph()
    s.grafo.add_edge("S", "T", capacidade=5)

    saida = io.StringIO()

    with redirect_stdout(saida):
        s.fluxo_maximo()

    assert "requer um grafo direcionado" in saida.getvalue()

    print("OK: testes de fluxo maximo")


def testar_a_estrela():
    s.grafo = nx.Graph()
    s.grafo.add_edge("A", "B", peso=2)
    s.grafo.add_edge("B", "C", peso=2)
    s.grafo.add_edge("A", "C", peso=10)

    corpo = {
        "semimajorAxis": 100,
        "eccentricity": 0,
        "inclination": 0,
        "sideralOrbit": 365
    }

    with patch.object(
        s.tabela_hash,
        "buscar",
        side_effect=lambda nome: {"rel": nome}
    ), patch(
        "sistema.carregar_dados_corpo",
        return_value=corpo
    ), patch(
        "builtins.input",
        side_effect=["A", "C"]
    ):
        saida = io.StringIO()

        with redirect_stdout(saida):
            s.buscar_caminho_a_estrela()

    texto = saida.getvalue()

    assert "Caminho minimo (A*)" in texto
    assert "custo total: 4.00 km" in texto

    s.grafo = nx.Graph()
    s.grafo.add_edge("A", "B", peso=-1)

    with patch("builtins.input", side_effect=["A", "B"]):
        saida = io.StringIO()

        with redirect_stdout(saida):
            s.buscar_caminho_a_estrela()

    assert "peso nao negativo" in saida.getvalue()

    s.grafo = nx.Graph()
    s.grafo.add_nodes_from(["A", "B"])
    s.grafo.add_edge("A", "B", peso=1)

    with patch.object(
        s.tabela_hash,
        "buscar",
        side_effect=lambda nome: {"rel": nome}
    ), patch(
        "sistema.carregar_dados_corpo",
        return_value=corpo
    ), patch(
        "builtins.input",
        side_effect=["A", "B"]
    ):
        saida = io.StringIO()

        with redirect_stdout(saida):
            s.buscar_caminho_a_estrela()

    assert "custo total: 1.00 km" in saida.getvalue()

    print("OK: testes de A*")


if __name__ == "__main__":
    testar_trie()
    testar_distancia()
    testar_posicao_orbital()
    testar_huffman()
    testar_dijkstra()
    testar_kahn()
    testar_agm()
    testar_fluxo_maximo()
    testar_a_estrela()

    print("\nTodos os testes passaram.")
