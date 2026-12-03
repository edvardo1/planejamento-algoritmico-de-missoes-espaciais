class TrieNode:
    def __init__(self):
        self.filhos = {}
        self.conteudo = None
        self.end = False


class Trie:
    def __init__(self):
        self.root = TrieNode()
        self.nos_visitados = 0

    def insert(self, nome, conteudo):
        no = self.root

        for char in nome.lower():
            if char not in no.filhos:
                no.filhos[char] = TrieNode()

            no = no.filhos[char]

        no.end = True
        no.conteudo = conteudo

    def pesquisa(self, nome):
        no = self.root
        self.nos_visitados = 1

        for char in nome.lower():
            if char not in no.filhos:
                return None

            no = no.filhos[char]
            self.nos_visitados += 1

        if no.end:
            return no.conteudo

        return None

    def comeca_com(self, prefixo):
        no = self.root
        self.nos_visitados = 1

        for char in prefixo.lower():
            if char not in no.filhos:
                return []

            no = no.filhos[char]
            self.nos_visitados += 1

        return self.coleta(no)

    def coleta(self, no):
        bodies = []

        if no.end:
            bodies.append(no.conteudo)

        for child in no.filhos.values():
            self.nos_visitados += 1
            bodies.extend(self.coleta(child))

        return bodies

