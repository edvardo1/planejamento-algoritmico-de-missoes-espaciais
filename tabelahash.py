class TabelaHash:
    def __init__(self, capacidade):
        self.capacidade = capacidade
        self.tabela = [[] for _ in range(capacidade)]
        self.quantidade = 0
        self.colisoes = 0

    def funcao_hash(self, chave):
        indice = 0

        for char in chave.lower():
            indice = (indice * 31 + ord(char)) % self.capacidade

        return indice

    def inserir(self, chave, conteudo):
        indice = self.funcao_hash(chave)
        lista = self.tabela[indice]

        for i, elemento in enumerate(lista):
            if elemento[0] == chave.lower():
                lista[i] = (chave.lower(), conteudo)
                return

        if lista:
            self.colisoes += 1

        lista.append((chave.lower(), conteudo))
        self.quantidade += 1

    def buscar(self, chave):
        indice = self.funcao_hash(chave)
        lista = self.tabela[indice]

        for nome, conteudo in lista:
            if nome == chave.lower():
                return conteudo

        return None

    def fator_carga(self):
        return self.quantidade / self.capacidade
