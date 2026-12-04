class Grafo:
    def __init__(self, direcionado=False):
        self.adjacencia = {}
        self.direcionado = direcionado

    def adicionar_vertice(self, vertice):
        if vertice not in self.adjacencia:
            self.adjacencia[vertice] = {}

    def adicionar_aresta(self, origem, destino, peso=1, capacidade=1):
        if peso < 0:
            raise ValueError("o peso nao pode ser negativo.")

        if capacidade < 0:
            raise ValueError("a capacidade nao pode ser negativa.")

        self.adicionar_vertice(origem)
        self.adicionar_vertice(destino)

        self.adjacencia[origem][destino] = {
            "peso": peso,
            "capacidade": capacidade
        }

        if not self.direcionado:
            self.adjacencia[destino][origem] = {
                "peso": peso,
                "capacidade": capacidade
            }

    def remover_aresta(self, origem, destino):
        if origem in self.adjacencia:
            self.adjacencia[origem].pop(destino, None)

        if not self.direcionado and destino in self.adjacencia:
            self.adjacencia[destino].pop(origem, None)

    def remover_vertice(self, vertice):
        if vertice not in self.adjacencia:
            return

        del self.adjacencia[vertice]

        for vizinhos in self.adjacencia.values():
            vizinhos.pop(vertice, None)

    def vizinhos(self, vertice):
        return self.adjacencia.get(vertice, {})

    def vertices(self):
        return list(self.adjacencia.keys())

    def arestas(self):
        resultado = []

        for origem, vizinhos in self.adjacencia.items():
            for destino, dados in vizinhos.items():
                if self.direcionado or origem <= destino:
                    resultado.append((
                        origem,
                        destino,
                        dados["peso"],
                        dados["capacidade"]
                    ))

        return resultado

    def __str__(self):
        return str(self.adjacencia)

    def dijkstra(self, origem, destino):
        import heapq

        if origem not in self.adjacencia or destino not in self.adjacencia:
            return None

        distancias = {
            vertice: float("inf")
            for vertice in self.adjacencia
        }

        anteriores = {}
        distancias[origem] = 0

        fila = [(0, origem)]

        while fila:
            distancia_atual, atual = heapq.heappop(fila)

            if distancia_atual > distancias[atual]:
                continue

            if atual == destino:
                break

            for vizinho, dados in self.adjacencia[atual].items():
                nova_distancia = distancia_atual + dados["peso"]

                if nova_distancia < distancias[vizinho]:
                    distancias[vizinho] = nova_distancia
                    anteriores[vizinho] = atual

                    heapq.heappush(
                        fila,
                        (nova_distancia, vizinho)
                    )

        if distancias[destino] == float("inf"):
            return None

        caminho = []
        atual = destino

        while atual != origem:
            caminho.append(atual)
            atual = anteriores[atual]

        caminho.append(origem)
        caminho.reverse()

        return caminho, distancias[destino]
