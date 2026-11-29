#!/usr/bin/env python3
# =====================================================================
# E3.4 — Medição do COMPONENTE integrado (E2.6) — modelo 14
# SIRCA — Instituto Semear — Equipe D — Ciclo 3
#
# Mede as operações do componente da equipe (ListaEncadeada para guardar,
# IndicePorChave para achar pela chave, Pilha para desfazer), com o mesmo
# método e os mesmos volumes de E3_medicao_estruturas.py.
#
# Pasta de trabalho: E3_medicao_estruturas.py, E3_medicao_componente.py,
# estruturas.py, componente.py e chaves_frequencia.csv (todos juntos).
# Uso:   python3 E3_medicao_componente.py chaves_frequencia.csv
# Gera:  resultados_componente.csv e custos_componente.csv
#
# ATENÇÃO (Dossiê §7 / LGPD): não publique chaves_frequencia.csv.
# =====================================================================
import os as _os
import sys as _sys
_AQUI = _os.path.dirname(_os.path.abspath(__file__))
_sys.path.insert(0, _AQUI)
_sys.path.insert(0, _os.path.join(_os.path.dirname(_AQUI), "src"))
import os
import random
import tempfile
import sys
import time

from componente import ComponenteOrganizacao
from E3_medicao_estruturas import (SEMENTE, REPETICOES, DESCARTE,
                                   VOLUME_V3, VOLUME_V4, VOLUME_V5,
                                   carregar_chaves, gerar_replicada,
                                   gerar_sintetica, mediana)

AUSENTE = "ZZZZ|ZZZZ|9999-99-99"


def registro_da_chave(chave):
    partes = chave.split("|")
    return {"id": chave, "participante": partes[0], "oficina": partes[1],
            "data": partes[2]}


def montar_componente(chaves):
    componente = ComponenteOrganizacao("id")
    for chave in chaves:
        componente.adicionar(registro_da_chave(chave))
    return componente


# ----- operações medidas (cada uma recebe o componente e a chave) -----
def sequencial_na_lista(componente, chave):
    return componente.buscar_por_campo("id", chave)


def consulta_no_indice(componente, chave):
    return componente.buscar_por_chave(chave)


def remover_chave(componente, chave):
    return componente.remover(chave)


def adicionar_novo(componente, chave):
    return componente.adicionar({"id": chave})


def desfazer_ultima(componente, chave):
    return componente.desfazer()


def comparacoes_no_indice(componente, chave):
    """Quantos nós da cadeia do balde são examinados (fora do trecho medido)."""
    indice = componente.indice
    atual = indice._baldes[indice._posicao(chave)]
    contador = 0
    while atual is not None:
        contador = contador + 1
        if atual.valor[0] == chave:
            break
        atual = atual.proximo
    return contador


def medir(funcao, componente, alvos, antes=None, depois=None):
    """Cronometra UMA chamada por alvo. 'antes' e 'depois' (preparo e
    restauração do estado) ficam FORA do trecho cronometrado."""
    tempos = []
    for alvo in alvos:
        if antes is not None:
            antes(componente, alvo)
        t0 = time.perf_counter()
        funcao(componente, alvo)
        t1 = time.perf_counter()
        if depois is not None:
            depois(componente, alvo)
        tempos.append((t1 - t0) * 1000)
    return tempos[DESCARTE:]


def restaurar(componente, alvo):
    componente.desfazer()


def escrever_csv_temporario(chaves, caminho):
    arquivo = open(caminho, "w", encoding="utf-8")
    arquivo.write("id,participante,oficina,data\n")
    for chave in chaves:
        partes = chave.split("|")
        arquivo.write("%s,%s,%s,%s\n" % (chave, partes[0], partes[1], partes[2]))
    arquivo.close()


def aguardar_arquivo(caminho):
    """No Windows, antivírus ou OneDrive podem travar o arquivo recém-criado
    por alguns instantes (PermissionError). Tenta abrir até liberar, fora do
    trecho cronometrado."""
    for _ in range(40):
        try:
            arquivo = open(caminho, "r", encoding="utf-8")
            arquivo.close()
            return
        except PermissionError:
            time.sleep(0.5)


def apagar_arquivo(caminho):
    for _ in range(40):
        try:
            os.remove(caminho)
            return
        except PermissionError:
            time.sleep(0.5)


def medir_carga(caminho):
    tempos = []
    for _ in range(REPETICOES):
        aguardar_arquivo(caminho)
        componente = ComponenteOrganizacao("id")
        t0 = time.perf_counter()
        componente.carregar_csv(caminho)
        t1 = time.perf_counter()
        tempos.append((t1 - t0) * 1000)
    return mediana(tempos[DESCARTE:])


def main():
    if len(sys.argv) != 2:
        print("Uso: python3 E3_medicao_componente.py chaves_frequencia.csv")
        return
    sorteio = random.Random(SEMENTE)
    base = carregar_chaves(sys.argv[1])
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
    carga = []
    for rotulo, chaves in volumes:
        n = len(chaves)
        componente = montar_componente(chaves)
        alvos_medio = []
        for _ in range(REPETICOES):
            alvos_medio.append(sorteio.choice(chaves))
        # conferência: o índice devolve o registro certo
        for alvo in alvos_medio:
            assert componente.buscar_por_chave(alvo)["id"] == alvo
            assert len(componente.buscar_por_campo("id", alvo)) == 1
        casos = [
            ("médio", alvos_medio),
            ("melhor", [chaves[0]] * REPETICOES),
            ("pior", [AUSENTE] * REPETICOES),
        ]
        for caso, alvos in casos:
            for nome, funcao, tipo in (
                    ("Busca sequencial na lista encadeada (componente)",
                     sequencial_na_lista, "lista"),
                    ("Consulta no índice por chave (componente)",
                     consulta_no_indice, "indice")):
                tempos = medir(funcao, componente, alvos)
                if tipo == "lista":
                    comp = n      # a busca sempre percorre a lista inteira
                else:
                    contagens = []
                    for alvo in alvos[DESCARTE:]:
                        contagens.append(comparacoes_no_indice(componente, alvo))
                    comp = mediana(contagens)
                resultados.append((nome, rotulo, n, caso, mediana(tempos),
                                   min(tempos), max(tempos), comp))
        # operações que alteram o componente (caso médio)
        novos = []
        for i in range(REPETICOES):
            novos.append("NOVO|%d" % i)
        tempos = medir(adicionar_novo, componente, novos,
                       depois=restaurar)
        resultados.append(("Adicionar um registro (componente)", rotulo, n,
                           "médio", mediana(tempos), min(tempos), max(tempos),
                           "-"))
        tempos = medir(desfazer_ultima, componente, novos,
                       antes=adicionar_novo)
        resultados.append(("Desfazer um 'adicionar' (componente)", rotulo, n,
                           "médio", mediana(tempos), min(tempos), max(tempos),
                           "-"))
        tempos = medir(remover_chave, componente, alvos_medio,
                       depois=restaurar)
        resultados.append(("Remover um registro pela chave (componente)",
                           rotulo, n, "médio", mediana(tempos), min(tempos),
                           max(tempos), "-"))
        # custo de carga pelo próprio componente (lê CSV, valida, indexa)
        # o arquivo temporário fica na pasta temporária do sistema, fora da
        # pasta sincronizada (OneDrive) e do alcance de travas do antivírus
        caminho_temp = os.path.join(tempfile.gettempdir(), "carga_temporaria.csv")
        escrever_csv_temporario(chaves, caminho_temp)
        aguardar_arquivo(caminho_temp)
        carga.append(("Carga do CSV pelo componente", rotulo, n,
                      medir_carga(caminho_temp)))
        apagar_arquivo(caminho_temp)
        print("volume", rotulo, "medido")

    saida = open("resultados_componente.csv", "w", encoding="utf-8")
    saida.write("algoritmo,volume,n,caso,mediana_ms,minimo_ms,maximo_ms,comparacoes_mediana\n")
    for r in resultados:
        saida.write("%s,%s,%d,%s,%.6f,%.6f,%.6f,%s\n" % r)
    saida.close()
    saida = open("custos_componente.csv", "w", encoding="utf-8")
    saida.write("operacao,volume,n,tempo_ms\n")
    for c in carga:
        saida.write("%s,%s,%d,%.6f\n" % c)
    saida.close()
    print("Pronto: resultados_componente.csv, custos_componente.csv")


if __name__ == "__main__":
    main()
