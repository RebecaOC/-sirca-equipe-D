"""
Ordenação própria e busca por nome em coleção ordenada (E3.4, RF-05).

Só usa funções, listas, dicionários e laços. A ordenação é por inserção
(insertion sort): percorre a lista e coloca cada registro na posição certa
dentro da parte que já está ordenada.

Cada registro é um dicionário {campo: valor}, como no componente do E2.6.
A comparação ignora maiúsculas, minúsculas e acentos, para que "José",
"jose" e "JOSÉ" fiquem juntos na ordem.

Uso com o componente do E2.6:
    from componente import ComponenteOrganizacao
    from ordenacao import ordenar_por_campo, buscar_por_nome
    registros = list(componente.registros)       # lista dos dicionários
    ordenados = ordenar_por_campo(registros, "nome")
    achados = buscar_por_nome(ordenados, "nome", "Maria Fictícia")
"""

ACENTOS = {
    "á": "a", "à": "a", "â": "a", "ã": "a", "ä": "a",
    "é": "e", "è": "e", "ê": "e", "ë": "e",
    "í": "i", "ì": "i", "î": "i", "ï": "i",
    "ó": "o", "ò": "o", "ô": "o", "õ": "o", "ö": "o",
    "ú": "u", "ù": "u", "û": "u", "ü": "u",
    "ç": "c", "ñ": "n",
}


def normalizar(texto):
    """Devolve o texto em minúsculas, sem espaços nas pontas e sem acentos."""
    texto = str(texto).strip().casefold()
    resultado = ""
    for letra in texto:
        if letra in ACENTOS:
            resultado = resultado + ACENTOS[letra]
        else:
            resultado = resultado + letra
    return resultado


def chave_do_registro(registro, campo):
    """Valor do campo já normalizado (campo ausente vira texto vazio)."""
    return normalizar(registro.get(campo, ""))


def ordenar_por_campo(registros, campo):
    """Ordenação por inserção, do menor para o maior valor do campo.

    Não altera a lista recebida: devolve uma lista nova. É estável, ou seja,
    registros com o mesmo valor ficam na ordem em que chegaram.
    """
    ordenados = list(registros)
    # as chaves são calculadas uma única vez (normalizar é caro) e andam
    # em paralelo com os registros
    chaves = []
    for registro in ordenados:
        chaves.append(chave_do_registro(registro, campo))
    for i in range(1, len(ordenados)):
        atual = ordenados[i]
        chave_atual = chaves[i]
        j = i - 1
        # desloca para a direita os registros maiores que o atual
        while j >= 0 and chaves[j] > chave_atual:
            ordenados[j + 1] = ordenados[j]
            chaves[j + 1] = chaves[j]
            j = j - 1
        ordenados[j + 1] = atual
        chaves[j + 1] = chave_atual
    return ordenados


def esta_ordenada(registros, campo):
    """Confere se a lista está em ordem crescente pelo campo."""
    for i in range(1, len(registros)):
        if chave_do_registro(registros[i - 1], campo) > chave_do_registro(registros[i], campo):
            return False
    return True


def buscar_por_nome(ordenados, campo, valor):
    """Busca binária em lista já ordenada pelo campo.

    Devolve uma lista com todos os registros cujo campo é igual a `valor`
    (ignorando maiúsculas e acentos), na ordem da lista. Se não houver,
    devolve lista vazia. Há homônimos, então pode haver mais de um.
    """
    procurado = normalizar(valor)
    inicio = 0
    fim = len(ordenados) - 1
    achado = -1
    while inicio <= fim:
        meio = (inicio + fim) // 2
        chave = chave_do_registro(ordenados[meio], campo)
        if chave == procurado:
            achado = meio
            break
        if chave < procurado:
            inicio = meio + 1
        else:
            fim = meio - 1
    if achado == -1:
        return []
    # a busca caiu em algum dos iguais: abre para os dois lados
    esquerda = achado
    while esquerda > 0 and chave_do_registro(ordenados[esquerda - 1], campo) == procurado:
        esquerda = esquerda - 1
    direita = achado
    while direita < len(ordenados) - 1 and chave_do_registro(ordenados[direita + 1], campo) == procurado:
        direita = direita + 1
    return ordenados[esquerda:direita + 1]
