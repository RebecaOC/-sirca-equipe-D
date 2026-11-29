# -*- coding: utf-8 -*-
"""Indice de registros por chave.

Comparar a busca em lista com a busca por chave e o experimento central da
semana 10. Nao apague a versao lenta: ela e a base da comparacao.
"""


def indexar_por_chave(registros, campo_chave):
    """Devolve um dicionario chave -> lista de registros. Semana 10.

    Varios registros com a mesma chave ficam juntos na mesma lista.
    Registro sem o campo (ou com campo vazio) nao entra no indice.
    """
    indice = {}
    for r in registros:
        chave = r.get(campo_chave)
        if chave is None or chave == "":
            continue
        indice.setdefault(chave, []).append(r)
    return indice


def buscar_em_lista(registros, campo, valor):
    """Busca percorrendo item a item. Mantida de proposito para comparacao."""
    return [r for r in registros if r.get(campo) == valor]


def buscar_no_indice(indice, valor):
    """Busca usando o indice construido. Semana 10. Lista vazia se nao houver."""
    return list(indice.get(valor, []))
