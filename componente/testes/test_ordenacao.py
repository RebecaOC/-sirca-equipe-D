"""
Testes da ordenação própria. Rodar na pasta do projeto:
    python teste_ordenacao.py
Cada teste usa assert: se algo estiver errado, o programa para e mostra qual.
Todos os dados são fictícios.
"""
import sys
import os
import random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

from ordenacao import (buscar_por_nome, chave_do_registro, esta_ordenada,
                       normalizar, ordenar_por_campo)


def reg(nome, codigo=""):
    return {"nome": nome, "id": codigo}


def nomes(lista):
    return [r["nome"] for r in lista]


def teste_lista_vazia_e_com_um_item():
    assert ordenar_por_campo([], "nome") == []
    assert nomes(ordenar_por_campo([reg("Ana")], "nome")) == ["Ana"]


def teste_ordena_lista_embaralhada():
    lista = [reg("Carla"), reg("Ana"), reg("Beto")]
    assert nomes(ordenar_por_campo(lista, "nome")) == ["Ana", "Beto", "Carla"]


def teste_lista_ja_ordenada_e_inversa():
    certa = [reg("Ana"), reg("Beto"), reg("Carla")]
    assert nomes(ordenar_por_campo(certa, "nome")) == ["Ana", "Beto", "Carla"]
    inversa = [reg("Carla"), reg("Beto"), reg("Ana")]
    assert nomes(ordenar_por_campo(inversa, "nome")) == ["Ana", "Beto", "Carla"]


def teste_nao_altera_a_lista_original():
    lista = [reg("Carla"), reg("Ana")]
    ordenar_por_campo(lista, "nome")
    assert nomes(lista) == ["Carla", "Ana"]


def teste_ignora_maiusculas_e_acentos():
    lista = [reg("zélia"), reg("Álvaro"), reg("alberto"), reg("JOSÉ"), reg("jose")]
    resultado = nomes(ordenar_por_campo(lista, "nome"))
    assert resultado == ["alberto", "Álvaro", "JOSÉ", "jose", "zélia"], resultado


def teste_e_estavel_com_nomes_iguais():
    lista = [reg("Maria", "1"), reg("Ana", "2"), reg("Maria", "3"), reg("Maria", "4")]
    resultado = ordenar_por_campo(lista, "nome")
    assert [r["id"] for r in resultado] == ["2", "1", "3", "4"]


def teste_campo_ausente_vai_para_o_inicio():
    lista = [reg("Beto"), {"id": "9"}, reg("Ana")]
    resultado = ordenar_por_campo(lista, "nome")
    assert resultado[0]["id"] == "9"
    assert esta_ordenada(resultado, "nome")


def teste_confere_com_a_ordenacao_da_linguagem():
    sorteio = random.Random(20262)
    letras = "abcdefghij"
    for tamanho in [0, 1, 2, 5, 50, 300]:
        lista = []
        for i in range(tamanho):
            nome = ""
            for _ in range(sorteio.randint(1, 4)):
                nome = nome + sorteio.choice(letras)
            lista.append(reg(nome, str(i)))
        minha = ordenar_por_campo(lista, "nome")
        nativa = sorted(lista, key=lambda r: chave_do_registro(r, "nome"))
        assert minha == nativa, tamanho  # sorted também é estável
        assert esta_ordenada(minha, "nome")


def teste_busca_encontra_e_nao_encontra():
    ordenados = ordenar_por_campo([reg("Carla"), reg("Ana"), reg("Beto"), reg("Davi")], "nome")
    assert nomes(buscar_por_nome(ordenados, "nome", "Beto")) == ["Beto"]
    assert nomes(buscar_por_nome(ordenados, "nome", "Ana")) == ["Ana"]
    assert nomes(buscar_por_nome(ordenados, "nome", "Davi")) == ["Davi"]
    assert buscar_por_nome(ordenados, "nome", "Zeca") == []
    assert buscar_por_nome([], "nome", "Ana") == []


def teste_busca_ignora_maiusculas_e_acentos():
    ordenados = ordenar_por_campo([reg("José"), reg("Ana")], "nome")
    assert nomes(buscar_por_nome(ordenados, "nome", " JOSE ")) == ["José"]


def teste_busca_devolve_todos_os_homonimos():
    lista = [reg("Maria", "1"), reg("Ana", "2"), reg("Maria", "3"), reg("Zeca", "4"), reg("Maria", "5")]
    ordenados = ordenar_por_campo(lista, "nome")
    achados = buscar_por_nome(ordenados, "nome", "maria")
    assert [r["id"] for r in achados] == ["1", "3", "5"]


def teste_normalizar():
    assert normalizar("  ÁÉÍÓÚ Çã ") == "aeiou ca"


if __name__ == "__main__":
    testes = [valor for nome, valor in sorted(globals().items()) if nome.startswith("teste_")]
    for teste in testes:
        teste()
        print("ok  ", teste.__name__)
    print(len(testes), "testes passaram")
