class HuffmanNode:
    def __init__(self, char, freq, esq=None, dir=None):
        self.char = char
        self.freq = freq
        self.esq = esq
        self.dir = dir

def huffman(texto):
    freq = {}
    for c in texto:
        freq[c] = freq.get(c, 0) + 1

    if not freq:
        return {
            "frequencias": freq,
            "arvore": None,
            "codigos": {},
            "codificado": "",
            "bits_originais": 0,
            "bits_comprimidos": 0,
            "razao": 0
        }

    nodes = [HuffmanNode(c, f) for c, f in freq.items()]

    while len(nodes) > 1:
        nodes.sort(key=lambda n: n.freq)
        a = nodes.pop(0)
        b = nodes.pop(0)
        pai = HuffmanNode(None, a.freq + b.freq, a, b)
        nodes.append(pai)

    raiz = nodes[0]
    codigos = {}

    def gerar_codigos(no, codigo=""):
        if no.char is not None:
            codigos[no.char] = codigo if codigo else "0"
            return

        gerar_codigos(no.esq, codigo + "0")
        gerar_codigos(no.dir, codigo + "1")

    gerar_codigos(raiz)

    codificado = "".join(codigos[c] for c in texto)
    bits_originais = len(texto.encode("utf-8")) * 8
    bits_comprimidos = len(codificado)

    razao = (
        bits_comprimidos / bits_originais
        if bits_originais > 0
        else 0
    )

    return {
        "frequencias": freq,
        "arvore": raiz,
        "codigos": codigos,
        "codificado": codificado,
        "bits_originais": bits_originais,
        "bits_comprimidos": bits_comprimidos,
        "razao": razao
    }
