#!/usr/bin/env python3
# =====================================================================
# E3.4 — Comparação experimental de desempenho (modelo 14)
# SIRCA — Instituto Semear — Equipe D — Ciclo 3
#
# Compara três formas de localizar um registro de frequência pela chave
# (participante | oficina | data, a mesma chave única da RN-03):
#   1. busca linear em lista;
#   2. busca binária em lista ordenada;
#   3. consulta em dicionário.
#
# Só usa o que o curso já trabalhou: funções, listas, dicionários,
# laços, o módulo time (contador de alta resolução) e random (com semente).
#
# Uso:   python3 E3_medicao_estruturas.py chaves_frequencia.csv
# Gera:  resultados_medicao.csv   (consulta: um resultado por linha)
#        custos_preparatorios.csv (carga, ordenação, dicionário, memória)
#        ambiente.txt             (versões do ambiente de execução)
#
# ATENÇÃO (Dossiê §7 / LGPD): chaves_frequencia.csv vem da base do
# Instituto Semear. Não publique esse arquivo em repositório aberto.
# Para gerá-lo, no psql:
#   \copy (SELECT cod_participante, cod_oficina, data_frequencia
#          FROM FREQUENCIA ORDER BY cod_frequencia)
#         TO 'chaves_frequencia.csv' WITH (FORMAT csv, HEADER)
# =====================================================================
import os as _os
import sys as _sys
_AQUI = _os.path.dirname(_os.path.abspath(__file__))
_sys.path.insert(0, _AQUI)
_sys.path.insert(0, _os.path.join(_os.path.dirname(_AQUI), "src"))
import random
import sys
import time
import platform

SEMENTE = 20262        # mesma semente => mesma massa e mesmos sorteios
REPETICOES = 35        # 30 válidas + 5 de aquecimento descartadas
DESCARTE = 5
VOLUME_V3 = 10000      # base real replicada
VOLUME_V4 = 50000      # massa sintética
VOLUME_V5 = 100000     # massa sintética


# ---------------- as três formas de consulta ------------------------
def busca_linear(lista, chave):
    for i in range(len(lista)):
        if lista[i] == chave:
            return i
    return -1


def busca_binaria(lista, chave):
    inicio = 0
    fim = len(lista) - 1
    while inicio <= fim:
        meio = (inicio + fim) // 2
        if lista[meio] == chave:
            return meio
        if lista[meio] < chave:
            inicio = meio + 1
        else:
            fim = meio - 1
    return -1


def consulta_dicionario(dicionario, chave):
    return dicionario.get(chave, -1)


# Versões que CONTAM comparações. Rodam fora do trecho cronometrado,
# para o contador não pesar no tempo.
def comparacoes_linear(lista, chave):
    contador = 0
    for i in range(len(lista)):
        contador = contador + 1
        if lista[i] == chave:
            break
    return contador


def comparacoes_binaria(lista, chave):
    contador = 0
    inicio = 0
    fim = len(lista) - 1
    while inicio <= fim:
        meio = (inicio + fim) // 2
        contador = contador + 1
        if lista[meio] == chave:
            break
        if lista[meio] < chave:
            inicio = meio + 1
        else:
            fim = meio - 1
    return contador


# ---------------- carga e massas de dados ----------------------------
def carregar_chaves(caminho):
    """Lê o arquivo e monta a lista de chaves 'P021|OF10|2025-04-10'."""
    arquivo = open(caminho, "r", encoding="utf-8")
    linhas = arquivo.readlines()
    arquivo.close()
    chaves = []
    for i in range(1, len(linhas)):          # linha 0 é o cabeçalho
        partes = linhas[i].strip().split(",")
        chaves.append(partes[0] + "|" + partes[1] + "|" + partes[2])
    return chaves


def gerar_replicada(base, quantidade):
    """V3: repete a base real; cada cópia recebe o sufixo |cN (chave única)."""
    lista = []
    for i in range(quantidade):
        copia = i // len(base)
        chave = base[i % len(base)]
        if copia > 0:
            chave = chave + "|c" + str(copia)
        lista.append(chave)
    return lista


def gerar_sintetica(base, quantidade, sorteio):
    """V4 e V5: sorteia participante, oficina e data entre os valores reais
    (mantém a distribuição de cada campo); o sufixo |sN garante chave única."""
    participantes = []
    oficinas = []
    datas = []
    for chave in base:
        p = chave.split("|")
        participantes.append(p[0])
        oficinas.append(p[1])
        datas.append(p[2])
    lista = []
    for i in range(quantidade):
        chave = (sorteio.choice(participantes) + "|" + sorteio.choice(oficinas)
                 + "|" + sorteio.choice(datas) + "|s" + str(i))
        lista.append(chave)
    return lista


# ---------------- instrumentação ------------------------------------
def mediana(valores):
    ordenados = sorted(valores)
    n = len(ordenados)
    if n % 2 == 1:
        return ordenados[n // 2]
    return (ordenados[n // 2 - 1] + ordenados[n // 2]) / 2


def medir(funcao, estrutura, alvos):
    """Cronometra UMA chamada por alvo (nada é impresso aqui dentro).
    Devolve os tempos em ms, já sem as repetições de aquecimento."""
    tempos = []
    for alvo in alvos:
        t0 = time.perf_counter()
        funcao(estrutura, alvo)
        t1 = time.perf_counter()
        tempos.append((t1 - t0) * 1000)
    return tempos[DESCARTE:]


def medir_preparo(funcao, argumento):
    """Repete a operação preparatória e devolve a mediana, em ms."""
    tempos = []
    for _ in range(REPETICOES):
        t0 = time.perf_counter()
        funcao(argumento)
        t1 = time.perf_counter()
        tempos.append((t1 - t0) * 1000)
    return mediana(tempos[DESCARTE:])


def ordenar_copia(lista):
    return sorted(lista)


def montar_dicionario(lista):
    dicionario = {}
    for i in range(len(lista)):
        dicionario[lista[i]] = i
    return dicionario


def main():
    if len(sys.argv) != 2:
        print("Uso: python3 E3_medicao_estruturas.py chaves_frequencia.csv")
        return
    sorteio = random.Random(SEMENTE)
    base = carregar_chaves(sys.argv[1])

    # V1: amostra aleatória de 1.000 chaves reais; V2: base completa
    amostra = list(base)
    sorteio.shuffle(amostra)
    volumes = [
        ("V1", amostra[:1000]),
        ("V2", base),
        ("V3", gerar_replicada(base, VOLUME_V3)),
        ("V4", gerar_sintetica(base, VOLUME_V4, sorteio)),
        ("V5", gerar_sintetica(base, VOLUME_V5, sorteio)),
    ]

    resultados = []
    preparo = []
    for rotulo, lista in volumes:
        n = len(lista)
        ordenada = sorted(lista)
        dicionario = montar_dicionario(lista)
        # alvos: 35 chaves sorteadas (caso médio), com a mesma semente
        alvos_medio = []
        for _ in range(REPETICOES):
            alvos_medio.append(sorteio.choice(lista))
        ausente = "ZZZZ|ZZZZ|9999-99-99"            # chave que não existe
        casos = [
            # caso, alvo p/ linear, alvo p/ binária, alvo p/ dicionário
            ("médio", alvos_medio, alvos_medio, alvos_medio),
            ("melhor", [lista[0]] * REPETICOES,
             [ordenada[(n - 1) // 2]] * REPETICOES, [lista[0]] * REPETICOES),
            ("pior", [ausente] * REPETICOES, [ausente] * REPETICOES,
             [ausente] * REPETICOES),
        ]
        for caso, a_lin, a_bin, a_dic in casos:
            conjuntos = [
                ("Busca linear em lista", busca_linear, lista, a_lin,
                 comparacoes_linear),
                ("Busca binária em lista ordenada", busca_binaria, ordenada,
                 a_bin, comparacoes_binaria),
                ("Consulta em dicionário", consulta_dicionario, dicionario,
                 a_dic, None),
            ]
            for nome, funcao, estrutura, alvos, contadora in conjuntos:
                tempos = medir(funcao, estrutura, alvos)
                if contadora is None:
                    comp = 1          # acesso direto: não há laço a contar
                else:
                    contagens = []
                    for alvo in alvos[DESCARTE:]:
                        contagens.append(contadora(estrutura, alvo))
                    comp = mediana(contagens)
                resultados.append((nome, rotulo, n, caso, mediana(tempos),
                                   min(tempos), max(tempos), comp))

        # custos preparatórios (mediana de 35 repetições, 5 descartadas)
        if rotulo == "V2":
            preparo.append(("Carga do arquivo para lista", rotulo, n,
                            medir_preparo(carregar_chaves, sys.argv[1]), ""))
        preparo.append(("Ordenação da lista por chave", rotulo, n,
                        medir_preparo(ordenar_copia, lista), ""))
        preparo.append(("Construção do dicionário", rotulo, n,
                        medir_preparo(montar_dicionario, lista),
                        "memória: lista %d bytes; dicionário %d bytes" %
                        (sys.getsizeof(lista), sys.getsizeof(dicionario))))

    saida = open("resultados_medicao.csv", "w", encoding="utf-8")
    saida.write("algoritmo,volume,n,caso,mediana_ms,minimo_ms,maximo_ms,comparacoes_mediana\n")
    for r in resultados:
        saida.write("%s,%s,%d,%s,%.6f,%.6f,%.6f,%s\n" % r)
    saida.close()
    saida = open("custos_preparatorios.csv", "w", encoding="utf-8")
    saida.write("operacao,volume,n,tempo_ms,observacao\n")
    for p in preparo:
        saida.write("%s,%s,%d,%.6f,%s\n" % p)
    saida.close()
    saida = open("ambiente.txt", "w", encoding="utf-8")
    saida.write("sistema=%s\npython=%s\nprocessador=%s\nsemente=%d\nrepeticoes=%d (descartadas %d)\n" %
                (platform.platform(), platform.python_version(),
                 platform.processor(), SEMENTE, REPETICOES, DESCARTE))
    saida.close()
    print("Pronto: resultados_medicao.csv, custos_preparatorios.csv, ambiente.txt")


if __name__ == "__main__":
    main()
