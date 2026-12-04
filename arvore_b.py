import math


class No:
    def __init__(self, folha=True):
        self.chaves = []
        self.filhos = []
        self.folha = folha


class ArvoreB:
    def __init__(self, grau_minimo=3):
        self.raiz = No()
        self.grau_minimo = grau_minimo
        self.divisoes = 0
        self.quantidade = 0

    def inserir(self, chave, valor):
        chave = float(chave)

        if not math.isfinite(chave):
            return

        no = self.raiz

        if len(no.chaves) == 2 * self.grau_minimo - 1:
            nova_raiz = No(folha=False)
            nova_raiz.filhos.append(no)
            self.raiz = nova_raiz
            self._dividir_filho(nova_raiz, 0)
            no = nova_raiz

        self._inserir_nao_cheio(no, chave, valor)

    def _inserir_nao_cheio(self, no, chave, valor):
        i = 0

        while i < len(no.chaves) and chave > no.chaves[i][0]:
            i += 1

        if i < len(no.chaves) and chave == no.chaves[i][0]:
            no.chaves[i][1].append(valor)
            self.quantidade += 1
            return

        if no.folha:
            no.chaves.insert(i, (chave, [valor]))
            self.quantidade += 1
            return

        filho = no.filhos[i]

        if len(filho.chaves) == 2 * self.grau_minimo - 1:
            self._dividir_filho(no, i)

            if chave == no.chaves[i][0]:
                no.chaves[i][1].append(valor)
                self.quantidade += 1
                return

            if chave > no.chaves[i][0]:
                i += 1

        self._inserir_nao_cheio(no.filhos[i], chave, valor)

    def _dividir_filho(self, pai, indice):
        t = self.grau_minimo
        filho = pai.filhos[indice]
        novo = No(folha=filho.folha)

        mediana = filho.chaves[t - 1]

        novo.chaves = filho.chaves[t:]
        filho.chaves = filho.chaves[:t - 1]

        if not filho.folha:
            novo.filhos = filho.filhos[t:]
            filho.filhos = filho.filhos[:t]

        pai.filhos.insert(indice + 1, novo)
        pai.chaves.insert(indice, mediana)

        self.divisoes += 1

    def intervalo(self, minimo, maximo):
        minimo = float(minimo)
        maximo = float(maximo)

        if minimo > maximo:
            minimo, maximo = maximo, minimo

        resultado = []
        self._intervalo(self.raiz, minimo, maximo, resultado)
        return resultado

    def _intervalo(self, no, minimo, maximo, resultado):
        for i, (chave, valores) in enumerate(no.chaves):
            if chave > maximo:
                if not no.folha:
                    self._intervalo(
                        no.filhos[i], minimo, maximo, resultado
                    )
                return

            if chave >= minimo:
                if not no.folha:
                    self._intervalo(
                        no.filhos[i], minimo, maximo, resultado
                    )

                resultado.extend(valores)

        if not no.folha and no.chaves[-1][0] < maximo:
            self._intervalo(
                no.filhos[-1], minimo, maximo, resultado
            )

    def altura(self):
        altura = 0
        no = self.raiz

        while no is not None:
            altura += 1

            if no.folha:
                break

            no = no.filhos[0]

        return altura
