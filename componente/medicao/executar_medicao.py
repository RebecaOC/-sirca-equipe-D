# -*- coding: utf-8 -*-
"""Roteiro da medicao experimental — semanas 11 e 13.

Gera as tabelas do Relatorio de Comparacao Experimental de Desempenho com
dados FICTICIOS (nenhum dado real e usado), a partir da raiz do repositorio:

    python componente/medicao/executar_medicao.py

Tres blocos:
  1. busca linear x busca binaria sobre lista de inteiros;
  2. ordenacao por selecao x por insercao x sorted() da linguagem;
  3. busca de participante do SIRCA por codigo (indice hash, RF-04) e por
     nome (busca binaria em colecao ordenada, RF-05).

A medicao completa do E3.4 (35 repeticoes, volumes V1 a V5 sobre a base de
frequencias, componente do E2.6) esta em E3_medicao_*.py nesta mesma pasta;
veja o LEIA-ME.md dela.
"""

import os
import platform
import random
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
sys.path.insert(0, os.path.join(os.path.dirname(AQUI), "src"))

from instrumentacao import medir  # noqa: E402
import busca  # noqa: E402
from sirca import Sirca  # noqa: E402

SEMENTE = 20262
VOLUMES = [100, 500, 1000, 5000, 10000, 50000]
VOLUMES_ORDENACAO = [100, 500, 1000, 2000]  # selecao/insercao sao O(n^2)
VOLUMES_SIRCA = [100, 1000, 10000, 50000]


def linha(n, nome, r):
    print("%d;%s;%s;%s;%s" % (n, nome, r["media_ms"], r["mediana_ms"], r["desvio_ms"]))


def bloco_busca():
    print("# 1. Busca em lista de inteiros (pior caso: ultimo elemento)")
    print("volume;algoritmo;media_ms;mediana_ms;desvio_ms")
    for n in VOLUMES:
        dados = list(range(n))
        alvo = n - 1
        linha(n, "linear", medir(busca.busca_linear, dados, alvo))
        # a ordem da lista e garantida aqui; a verificacao O(n) fica fora da medicao
        linha(n, "binaria", medir(busca.busca_binaria, dados, alvo, verificar_ordem=False))


def bloco_ordenacao():
    print("\n# 2. Ordenacao (lista embaralhada, semente %d)" % SEMENTE)
    print("volume;algoritmo;media_ms;mediana_ms;desvio_ms")
    for n in VOLUMES_ORDENACAO:
        dados = list(range(n))
        random.Random(SEMENTE).shuffle(dados)
        linha(n, "selecao", medir(busca.ordenacao_por_selecao, dados, repeticoes=5, aquecimento=1))
        linha(n, "insercao", medir(busca.ordenacao_por_insercao, dados, repeticoes=5, aquecimento=1))
        linha(n, "sorted", medir(sorted, dados, repeticoes=5, aquecimento=1))


def bloco_sirca():
    print("\n# 3. Busca de participante no SIRCA (nomes ficticios)")
    print("volume;algoritmo;media_ms;mediana_ms;desvio_ms")
    for n in VOLUMES_SIRCA:
        sirca = Sirca()
        sorteio = random.Random(SEMENTE)
        for i in range(n):
            sirca.cadastrar_participante("P%06d" % i, "Pessoa %05d" % sorteio.randrange(n))
        alvo_codigo = "P%06d" % (n - 1)
        sirca.buscar_por_nome("Pessoa 00000")  # prepara a ordenacao fora da medicao
        linha(n, "codigo (indice hash)", medir(sirca.buscar_por_codigo, alvo_codigo))
        linha(n, "nome (busca binaria)", medir(sirca.buscar_por_nome, "Pessoa 00000"))


def main():
    bloco_busca()
    bloco_ordenacao()
    bloco_sirca()
    print()
    print("Ambiente desta medicao:")
    print("  sistema: %s" % platform.platform())
    print("  processador: %s" % (platform.processor() or "nao informado"))
    print("  python: %s" % platform.python_version())
    print("Declare no relatorio tambem a memoria do computador.")


if __name__ == "__main__":
    main()
