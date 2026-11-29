#!/usr/bin/env python3
# =====================================================================
# E3.4 — Medição da ordenação própria (ordenação por inserção)
# SIRCA — Instituto Semear — Equipe D — Ciclo 3
#
# Compara, nos volumes V1, V2 e V3, a ordenação própria (ordenacao.py)
# com a ordenação nativa da linguagem (sorted), em três casos:
#   médio  = registros em ordem embaralhada (semente 20262)
#   melhor = lista que já está ordenada
#   pior   = lista em ordem inversa
# V4 e V5 não são medidos: a ordenação por inserção leva minutos
# por repetição nesses volumes (limitação declarada no relatório).
#
# Uso:   python E3_medicao_ordenacao.py chaves_frequencia.csv
# Fica na mesma pasta de ordenacao.py, E3_medicao_estruturas.py e
# chaves_frequencia.csv. NÃO use python -I.
# Gera:  ordenacao_propria.csv
# Leva alguns minutos; não use o computador enquanto roda.
# =====================================================================
import os as _os
import sys as _sys
_AQUI = _os.path.dirname(_os.path.abspath(__file__))
_sys.path.insert(0, _AQUI)
_sys.path.insert(0, _os.path.join(_os.path.dirname(_AQUI), "src"))
import random
import sys
import time

from E3_medicao_estruturas import (DESCARTE, REPETICOES, SEMENTE, carregar_chaves,
                                   gerar_replicada, mediana)
from ordenacao import chave_do_registro, ordenar_por_campo


def ordenar_nativo(registros):
    return sorted(registros, key=lambda r: chave_do_registro(r, "chave"))


def ordenar_proprio(registros):
    return ordenar_por_campo(registros, "chave")


def medir(funcao, registros, repeticoes):
    tempos = []
    for _ in range(repeticoes):
        t0 = time.perf_counter()
        funcao(registros)
        t1 = time.perf_counter()
        tempos.append((t1 - t0) * 1000)
    return tempos[DESCARTE:]


def main():
    if len(sys.argv) < 2:
        print("Uso: python E3_medicao_ordenacao.py chaves_frequencia.csv")
        return
    repeticoes = REPETICOES
    if len(sys.argv) > 2:          # só para teste rápido
        repeticoes = int(sys.argv[2])
    base = carregar_chaves(sys.argv[1])
    volumes = [("V1", base[:1000]), ("V2", base),
               ("V3", gerar_replicada(base, 10000))]
    saida = open("ordenacao_propria.csv", "w", encoding="utf-8")
    saida.write("algoritmo,volume,n,caso,mediana_ms,minimo_ms,maximo_ms\n")
    for rotulo, chaves in volumes:
        registros = []
        for chave in chaves:
            registros.append({"chave": chave})
        sorteio = random.Random(SEMENTE)
        embaralhada = list(registros)
        sorteio.shuffle(embaralhada)
        ordenada = ordenar_nativo(registros)
        inversa = list(reversed(ordenada))
        casos = [("médio", embaralhada), ("melhor", ordenada), ("pior", inversa)]
        for caso, entrada in casos:
            for nome, funcao in [("Ordenação própria (inserção)", ordenar_proprio),
                                 ("Ordenação nativa (sorted)", ordenar_nativo)]:
                tempos = medir(funcao, entrada, repeticoes)
                saida.write("%s,%s,%d,%s,%.6f,%.6f,%.6f\n" % (
                    nome, rotulo, len(entrada), caso, mediana(tempos),
                    min(tempos), max(tempos)))
                saida.flush()
        print("volume", rotulo, "medido")
    saida.close()
    print("Pronto: ordenacao_propria.csv")


if __name__ == "__main__":
    main()
