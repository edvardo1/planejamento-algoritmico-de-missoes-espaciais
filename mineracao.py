import hashlib

CATALOGO = {
    "ferro": {
        "peso": 5,
        "valor": 10
    },
    "ouro": {
        "peso": 3,
        "valor": 30
    },
    "cobre": {
        "peso": 4,
        "valor": 15
    },
    "titanio": {
        "peso": 2,
        "valor": 25
    },
    "platina": {
        "peso": 2,
        "valor": 40
    }
}


def gerar_deposito(nome):
    dados = hashlib.sha256(nome.lower().encode("utf-8")).digest()

    deposito = {}

    for i, minerio in enumerate(CATALOGO):
        inicio = i * 2
        quantidade = int.from_bytes(
            dados[inicio:inicio + 2],
            "big"
        ) % 6

        if quantidade > 0:
            deposito[minerio] = quantidade

    if not deposito:
        indice = dados[10] % len(CATALOGO)
        minerio = list(CATALOGO)[indice]
        deposito[minerio] = 1

    return deposito


def gerar_itens(corpos):
    itens = []

    for corpo in corpos:
        deposito = gerar_deposito(corpo["name"])

        for minerio, quantidade in deposito.items():
            for _ in range(quantidade):
                itens.append({
                    "corpo": corpo["name"],
                    "minerio": minerio,
                    "peso": CATALOGO[minerio]["peso"],
                    "valor": CATALOGO[minerio]["valor"]
                })

    return itens


def mochila_01(itens, capacidade):
    n = len(itens)

    dp = [
        [0] * (capacidade + 1)
        for _ in range(n + 1)
    ]

    for i in range(1, n + 1):
        item = itens[i - 1]

        for c in range(capacidade + 1):
            dp[i][c] = dp[i - 1][c]

            if item["peso"] <= c:
                valor = (
                    dp[i - 1][c - item["peso"]]
                    + item["valor"]
                )

                if valor > dp[i][c]:
                    dp[i][c] = valor

    selecionados = []
    c = capacidade

    for i in range(n, 0, -1):
        if dp[i][c] != dp[i - 1][c]:
            item = itens[i - 1]
            selecionados.append(item)
            c -= item["peso"]

    selecionados.reverse()

    return selecionados, dp[n][capacidade]
