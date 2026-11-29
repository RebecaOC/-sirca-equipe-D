#!/usr/bin/env python3
# =====================================================================
# E3.4 — Medição da BUSCA POR NOME (RF-05) no componente do repositório
# SIRCA — Instituto Semear — Equipe D — Ciclo 3
#
# Compara:
#   - busca sequencial pelo nome na lista encadeada
#     (ComponenteOrganizacao.buscar_por_campo, componente.py)
#   - busca binária pelo nome em coleção ordenada
#     (Sirca.buscar_por_nome, sirca.py; ordenação por merge sort)
# e mede à parte o custo de PREPARO da busca binária (ordenar a coleção).
#
# Mesmo método do restante do E3.4: time.perf_counter, 35 repetições
# (5 de aquecimento descartadas), mediana, mínimo e máximo em ms,
# semente 20262. Volumes V1 (1.000), V2 (padrão 1.791, ou o número passado
# na linha de comando), V3 (10.000), V4 (50.000) e V5 (100.000).
#
# Os nomes são FICTÍCIOS (sorteados de listas de nomes comuns); nenhum dado
# real é usado e o script não lê chaves_frequencia.csv.
#
# Uso (dentro de componente/medicao/):   python E3_medicao_nomes.py [n_V2]
# Gera: resultados_nomes.csv e custos_nomes.csv
# NÃO use python -I. Não use o computador enquanto roda.
# =====================================================================
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
sys.path.insert(0, os.path.join(os.path.dirname(AQUI), "src"))

import random
import sys
import time

from componente import ComponenteOrganizacao
from sirca import Sirca
from E3_medicao_estruturas import DESCARTE, REPETICOES, SEMENTE, mediana

AUSENTE = "Zzyzx Qwxyz Nonexistente"

PRIMEIROS = ["Ana", "Beatriz", "Carlos", "Daniel", "Eduarda", "Felipe", "Gabriela",
             "Heitor", "Isabela", "João", "Karen", "Lucas", "Marina", "Nicolas",
             "Olívia", "Pedro", "Quésia", "Rafael", "Sofia", "Thiago", "Úrsula",
             "Vitor", "Wesley", "Yasmin", "Zélia", "Alice", "Bruno", "Camila",
             "Diego", "Elisa", "Fábio", "Giovana", "Hugo", "Iara", "Jonas",
             "Larissa", "Murilo", "Natália", "Otávio", "Paula"]
MEIOS = ["Aparecida", "Augusto", "Cristina", "Eduardo", "Fernanda", "Gonçalo",
         "Helena", "Ivo", "Júlia", "Kléber", "Luísa", "Miguel", "Neusa", "Orlando",
         "Patrícia", "Renato", "Sandra", "Tadeu", "Valéria", "Xavier", "Álvaro",
         "Célia", "Dalva", "Érico", "Flávia", "Glória", "Heloísa", "Ícaro",
         "Jacó", "Letícia", "Márcio", "Nilza", "Odete", "Péricles", "Rosana",
         "Sérgio", "Tereza", "Ubirajara", "Vera", "Wilson"]
ULTIMOS = ["Almeida", "Barbosa", "Carvalho", "Dias", "Esteves", "Ferreira", "Gomes",
           "Henrique", "Inácio", "Jesus", "Lima", "Macedo", "Nunes", "Oliveira",
           "Pereira", "Queiroz", "Ribeiro", "Santos", "Teixeira", "Uchoa",
           "Vieira", "Xavier", "Zanetti", "Araújo", "Batista", "Cardoso",
           "Duarte", "Fonseca", "Guimarães", "Honório", "Itaboraí", "Junqueira",
           "Leal", "Moreira", "Nogueira", "Ornelas", "Pacheco", "Rocha",
           "Siqueira", "Tavares", "Valadão", "Alves", "Borges", "Castro",
           "Domingues", "Evangelista", "Freitas", "Garcia", "Holanda", "Ilha",
           "Jordão", "Klein", "Lopes", "Medeiros", "Neves", "Ortiz", "Peixoto",
           "Rezende", "Souza", "Torres"]


def gerar_nomes(quantidade, sorteio):
    """Nomes fictícios 'Primeiro Meio Último'. Pode haver homônimos, como na
    base real (o componente devolve todos)."""
    nomes = []
    for _ in range(quantidade):
        nomes.append(sorteio.choice(PRIMEIROS) + " " + sorteio.choice(MEIOS)
                     + " " + sorteio.choice(ULTIMOS))
    return nomes


def montar_componente(nomes):
    componente = ComponenteOrganizacao("id")
    for i, nome in enumerate(nomes):
        componente.adicionar({"id": "P%06d" % i, "nome": nome})
    return componente


def montar_sirca(nomes):
    sirca = Sirca()
    for i, nome in enumerate(nomes):
        sirca.cadastrar_participante("P%06d" % i, nome)
    return sirca


def sequencial_por_nome(componente, nome):
    return componente.buscar_por_campo("nome", nome)


def binaria_por_nome(sirca, nome):
    return sirca.buscar_por_nome(nome).encontrados


def medir(funcao, componente, alvos, repeticoes):
    """Cronometra UMA chamada por alvo; devolve os tempos sem o aquecimento."""
    tempos = []
    for alvo in alvos:
        t0 = time.perf_counter()
        funcao(componente, alvo)
        t1 = time.perf_counter()
        tempos.append((t1 - t0) * 1000)
    return tempos[DESCARTE:]


def medir_preparo(nomes, repeticoes):
    """Ordena a coleção do zero a cada repetição (cadastro fica fora do tempo)."""
    tempos = []
    for _ in range(repeticoes):
        sirca = montar_sirca(nomes)
        t0 = time.perf_counter()
        sirca._por_nome.ordenar()
        t1 = time.perf_counter()
        tempos.append((t1 - t0) * 1000)
    return mediana(tempos[DESCARTE:])


def main():
    repeticoes = REPETICOES
    n_v2 = 1791
    if len(sys.argv) > 1:
        n_v2 = int(sys.argv[1])
    if len(sys.argv) > 2:          # só para teste rápido
        repeticoes = int(sys.argv[2])
    sorteio = random.Random(SEMENTE)
    volumes = [("V1", 1000), ("V2", n_v2), ("V3", 10000), ("V4", 50000), ("V5", 100000)]
    resultados = []
    custos = []
    for rotulo, n in volumes:
        nomes = gerar_nomes(n, sorteio)
        componente = montar_componente(nomes)
        sirca = montar_sirca(nomes)
        sirca.buscar_por_nome(nomes[0])       # preparo fora da consulta
        ordenados = list(sirca._por_nome)
        alvos_medio = []
        for _ in range(repeticoes):
            alvos_medio.append(sorteio.choice(nomes))
        # conferência: as duas buscas devolvem os mesmos participantes
        for alvo in alvos_medio[:10] + [AUSENTE]:
            a = sorted(r["id"] for r in componente.buscar_por_campo("nome", alvo))
            b = sorted(p.codigo for p in sirca.buscar_por_nome(alvo).encontrados)
            assert a == b, alvo
        achados = [len(sirca.buscar_por_nome(a).encontrados) for a in alvos_medio]
        meio = ordenados[len(ordenados) // 2].nome
        casos = [("médio", alvos_medio), ("melhor", [meio] * repeticoes),
                 ("pior", [AUSENTE] * repeticoes)]
        for caso, alvos in casos:
            for nome_alg, funcao, estrutura in (
                    ("Busca sequencial por nome na lista encadeada (componente)",
                     sequencial_por_nome, componente),
                    ("Busca binária por nome em coleção ordenada (SIRCA, RF-05)",
                     binaria_por_nome, sirca)):
                tempos = medir(funcao, estrutura, alvos, repeticoes)
                resultados.append((nome_alg, rotulo, n, caso, mediana(tempos),
                                   min(tempos), max(tempos),
                                   mediana(achados) if caso == "médio" else
                                   (0 if caso == "pior" else "-")))
        custos.append(("Ordenação da coleção por nome (preparo da busca binária)",
                       rotulo, n, medir_preparo(nomes, repeticoes)))
        print("volume", rotulo, "medido")

    saida = open("resultados_nomes.csv", "w", encoding="utf-8")
    saida.write("algoritmo,volume,n,caso,mediana_ms,minimo_ms,maximo_ms,registros_devolvidos_mediana\n")
    for r in resultados:
        saida.write("%s,%s,%d,%s,%.6f,%.6f,%.6f,%s\n" % r)
    saida.close()
    saida = open("custos_nomes.csv", "w", encoding="utf-8")
    saida.write("operacao,volume,n,tempo_ms\n")
    for c in custos:
        saida.write("%s,%s,%d,%.6f\n" % c)
    saida.close()
    print("Pronto: resultados_nomes.csv, custos_nomes.csv")


if __name__ == "__main__":
    main()
