Integrantes do grupo: Eduardo Beloni Mailan  
Linguagem escolhida: Python  

# Documentação da API (Fonte de dados)

Nome da API: The Solar System OpenData  
Endereço: https://api.le-systeme-solaire.net/en/  
Recursos/endpoints utilizados: https://api.le-systeme-solaire.net/rest/bodies/

Foi escolhida a API "The Solar System OpenData", porque apresenta os corpos do sistema solar.

Exemplos de requisições:
+ Aquisição feita inicialmente: `https://api.le-systeme-solaire.net/rest/bodies/?data=name,rel,bodyType`
+ Exemplo de aquisição feita dinamicamente (para Saturno): `https://api.le-systeme-solaire.net/rest/bodies/saturne`

Estrutura de dados obtidos:

Para a aquisição feita inicialmente, a estrutura de dados obtida é uma array JSON, com objetos JSON contendo o nome, a url, e o bodyType de todos os corpos.

Para a aquisição dinâmica que é feita quando é requisitada a descrição detalhada do corpo, é um objeto JSON com todos os fields do corpo.

# Modelagem

Os elementos são representados por uma variável global "corpos", que contém o nome, a url para mais informações, e o tipo de corpo.

Na segunda etapa, a estrutura utilizada para armazenar os dados dos corpos foi substituída por uma tabela hash, enquanto a Trie foi mantida para a pesquisa por prefixo e autocompletar.

Os atributos utilizados são os seguintes: "name", "rel", e "bodyType".

As operações implementadas são:
+ Listagem de corpos;
+ Pesquisa por nome exato;
+ Pesquisa por prefixo e autocompletar;
+ Ver detalhes de um corpo;
+ Filtrar por tipo;
+ Comprimir dados com Huffman;
+ Gerar depósitos de recursos;
+ Selecionar recursos utilizando a mochila 0/1;
+ Criar e analisar redes de conexões entre corpos;
+ Encontrar caminhos mínimos e rotas;
+ Detectar ciclos e ordenar dependências;
+ Encontrar árvores geradoras mínimas;
+ Calcular fluxo máximo.

As decisões do projeto foram optar por não guardar muitos dados dentro das estruturas, exceto os necessários para a aquisição de outros dados e filtragem. Os dados completos são requisitados apenas quando necessários, como, por exemplo, se o usuário quiser visualizar os detalhes de um corpo ou comprimir esses dados com Huffman.

# Estruturas de dados

## Trie

A estrutura escolhida inicialmente foi a Trie, implementada em Python. Ela armazena os nomes dos corpos celestes caractere por caractere, utilizando nós que possuem uma lista de filhos e um campo para guardar o conteúdo associado ao nome completo.

Essa estrutura foi escolhida porque pode facilmente implementar pesquisa por prefixo, o que é muito útil caso o usuário queira pesquisar por um nome, mas não queira digitar o nome completo ou não saiba o nome completo.

As operações implementadas foram inserção e busca por prefixo.

A inserção possui custo O(L), em que L é o comprimento do nome.

## Análise amortizada pelo método da contabilidade

Na Trie, o custo de inserir um nome depende de seu comprimento e da quantidade de nós novos que precisam ser criados. Definimos a função de potencial Φ(i) como a quantidade de nós existentes na árvore após a inserção (i). A variação do potencial é dada por:

ΔΦ(i) = Φ(i)-Φ(i-1)

Como cada nó novo aumenta o potencial, essa variação depende da quantidade de nós criados durante a inserção. Quando o prefixo do nome já existe na Trie, menos nós precisam ser criados e, por isso, o aumento do potencial é menor.

O custo amortizado é calculado por:

ĉ(i)=c(i)+ΔΦ(i)

em que c(i) é o custo real da inserção. O compartilhamento de prefixos reduz a criação de nós, por mais que seja necessário percorrer os caracteres do nome para fazer a inserção. Por isso, para um nome de comprimento L, o custo da operação continua sendo O(L).

## Tabela hash

A tabela hash foi implementada em Python e passou a armazenar os dados dos corpos celestes, permitindo a pesquisa por nome exato.

A estrutura utiliza uma função hash para calcular a posição de cada elemento. As colisões são tratadas por listas em cada posição da tabela.

As operações implementadas foram inserção e busca.

A busca e a inserção possuem custo médio O(1), mas podem chegar a O(n) no pior caso, quando muitos elementos ficam na mesma posição.

Eu escolhi essa estrutura porque ela é adequada para buscar dados a partir de um nome, enquanto a Trie continua sendo utilizada para pesquisa por prefixo e autocompletar.

## Árvore B

A árvore B foi implementada em Python para armazenar corpos celestes ordenados pelo raio médio e permitir consultas por intervalo.

Cada chave representa um raio e pode armazenar vários corpos com o mesmo valor.

As operações implementadas foram inserção e consulta por intervalo.

A inserção possui custo O(log n), e a consulta por intervalo possui custo O(log n + k), em que k é a quantidade de resultados encontrados.

# Algoritmo guloso escolhido

O algoritmo guloso escolhido foi Huffman, utilizado para fazer a compressão dos dados de um corpo celeste.

O sistema obtém os detalhes de um corpo por uma requisição dinâmica na API e transforma o objeto JSON em uma string. Em seguida, calcula a frequência de cada caractere presente no texto e constrói a árvore de Huffman, combinando sucessivamente os dois nós de menor frequência, e então, é gerado um código binário para cada caractere. Esses códigos são utilizados para produzir a string comprimida.

O sistema imprime a tabela de frequências, a árvore gerada, o dicionário de códigos e a taxa de compressão.

A escolha do algoritmo foi feita assim porque permite demonstrar uma estratégia gulosa aplicada à redução do tamanho dos dados transmitidos durante uma missão espacial.

# Otimização de recursos

Foi implementada a geração de depósitos de recursos e a seleção dos itens que maximizam o valor coletado respeitando uma capacidade.

O problema utilizado é a mochila 0/1, em que cada item pode ser escolhido uma vez ou não ser escolhido.

A solução foi implementada utilizando programação dinâmica, com complexidade O(nW), em que n é a quantidade de itens e W é a capacidade.

# Redes e planejamento

Os corpos celestes são representados como vértices e as conexões entre eles como arestas. As arestas possuem custo e podem possuir capacidade.

Eu utilizei a biblioteca NetworkX para implementar as operações de grafos.

As funcionalidades implementadas foram:

+ Criação de grafos direcionados e não direcionados;
+ Adição de conexões;
+ Criação automática de conexões utilizando distâncias orbitais aproximadas;
+ Busca de caminhos mínimos com Dijkstra;
+ Ordenação topológica e detecção de ciclos com Kahn;
+ Árvore geradora mínima com Kruskal;
+ Cálculo de fluxo máximo com Edmonds-Karp;
+ Análise da estrutura da rede, incluindo conectividade e vértices isolados.

As complexidades dos algoritmos utilizados são:

+ Dijkstra: O((V + E) log V);
+ Kahn: O(V + E);
+ Kruskal: O(E log E);
+ Edmonds-Karp: O(VE²).

V representa a quantidade de vértices e E a quantidade de arestas.

# Funcionalidade adicional

A funcionalidade adicional escolhida foi A*, utilizada para encontrar rotas entre corpos celestes.

O algoritmo utiliza o custo do caminho percorrido e uma estimativa da distância até o destino, calculada a partir de posições orbitais aproximadas.

A complexidade depende do grafo e da heurística utilizada. No pior caso, a quantidade de vértices explorados pode crescer exponencialmente.

As posições orbitais são aproximadas e não representam trajetórias astronômicas precisas.

# Integração e testes

Os testes foram realizados para verificar as operações das estruturas de dados e os algoritmos implementados.

Foram contemplados casos usuais, casos-limite, entradas inválidas, situações sem solução viável e grafos com diferentes tamanhos e configurações.

Também foram verificadas a consistência dos resultados, como os caminhos encontrados, a ordenação topológica, a árvore geradora mínima, o fluxo máximo e a solução da mochila 0/1.

# Instruções de uso

O programa depende da biblioteca externa NetworkX, pode ser instalada da seguinte forma:
`pip install networkx`

Antes de executar o sistema, precisa ser informada a chave da API na environment variable $SOLAIRETOKEN, após isso, executar:

`python sistema.py`
