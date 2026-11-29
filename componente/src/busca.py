# -*- coding: utf-8 -*-
"""Busca e ordenacao — semanas 11 e 12.

As ordenacoes devolvem uma lista NOVA e nao alteram a original. Nao usam
sorted() nem list.sort().
"""


def busca_linear(lista, alvo):
    """Percorre item a item. Devolve o indice ou -1."""
    for i in range(len(lista)):
        if lista[i] == alvo:
            return i
    return -1


def busca_binaria(lista_ordenada, alvo, verificar_ordem=True):
    """Corta o intervalo ao meio a cada passo. Devolve o indice ou -1.

    Pre-condicao: a lista precisa estar ordenada. Por seguranca a funcao
    verifica isso e levanta ValueError se nao estiver, em vez de devolver
    resposta errada. Essa verificacao percorre a lista inteira (O(n)); na
    MEDICAO de desempenho, passe verificar_ordem=False para medir so a
    busca (O(log n)), depois de garantir a ordem uma vez.
    """
    if verificar_ordem:
        for i in range(1, len(lista_ordenada)):
            if lista_ordenada[i - 1] > lista_ordenada[i]:
                raise ValueError("a lista precisa estar ordenada para a busca binaria")
    baixo, alto = 0, len(lista_ordenada) - 1
    while baixo <= alto:
        meio = (baixo + alto) // 2
        if lista_ordenada[meio] == alvo:
            return meio
        if lista_ordenada[meio] < alvo:
            baixo = meio + 1
        else:
            alto = meio - 1
    return -1


def ordenacao_por_selecao(lista):
    """Ordena selecionando o menor a cada passo. O(n^2)."""
    v = list(lista)
    n = len(v)
    for i in range(n - 1):
        menor = i
        for j in range(i + 1, n):
            if v[j] < v[menor]:
                menor = j
        if menor != i:
            v[i], v[menor] = v[menor], v[i]
    return v


def ordenacao_por_insercao(lista):
    """Ordena inserindo cada elemento na posicao correta. O(n^2); estavel."""
    v = list(lista)
    for i in range(1, len(v)):
        atual = v[i]
        j = i - 1
        while j >= 0 and v[j] > atual:
            v[j + 1] = v[j]
            j -= 1
        v[j + 1] = atual
    return v
