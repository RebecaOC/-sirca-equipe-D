# -*- coding: utf-8 -*-
"""Carrega os registros brutos e devolve uma lista de dicionarios.

Este modulo e o primeiro a ser implementado, na semana 5.
Cuidado: os arquivos brutos tem sujeira. Ler nao e limpar.
"""

import csv
import os
import re
import unicodedata
from datetime import date

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BRUTOS = os.path.join(RAIZ, "dados", "brutos")


def carregar_csv(caminho, encoding="utf-8", separador=","):
    """Le um arquivo csv e devolve uma lista de dicionarios.

    Atencao: o arquivo frequencia_export_sistema_antigo.csv esta em latin-1 e
    usa ponto e virgula como separador.
    """
    with open(caminho, newline="", encoding=encoding) as fh:
        return list(csv.DictReader(fh, delimiter=separador))


def normalizar_texto(valor):
    """Remove espacos sobrando e padroniza a caixa (MAIUSCULAS).

    Valor ausente (None) vira texto vazio. Acentos sao mantidos.
    """
    if valor is None:
        return ""
    return re.sub(r"\s+", " ", str(valor)).strip().upper()


_MESES = {"jan": 1, "fev": 2, "mar": 3, "abr": 4, "mai": 5, "jun": 6,
          "jul": 7, "ago": 8, "set": 9, "out": 10, "nov": 11, "dez": 12}


def _sem_acento(texto):
    return "".join(c for c in unicodedata.normalize("NFKD", texto)
                   if not unicodedata.combining(c))


def normalizar_data(valor):
    """Converte as varias formas de data encontradas para date.

    Formatos tratados: dd/mm/aaaa, aaaa-mm-dd, dd-mm-aa, dd/mm/aa e
    "d de mes de aaaa". Anos com dois digitos valem como 20aa.

    DECISAO (registrada para o relatorio de qualidade): o que nao converte
    (vazio, so mes/ano como 03/2026, data impossivel como 31/02/2026)
    devolve None, e o registro deve ser recusado ou revisado, nunca
    adivinhado.
    """
    if valor is None:
        return None
    texto = str(valor).strip()
    if not texto:
        return None
    try:
        m = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", texto)
        if m:
            return date(int(m[1]), int(m[2]), int(m[3]))
        m = re.fullmatch(r"(\d{2})[/-](\d{2})[/-](\d{4}|\d{2})", texto)
        if m:
            ano = int(m[3])
            if len(m[3]) == 2:
                ano += 2000
            return date(ano, int(m[2]), int(m[1]))
        m = re.fullmatch(r"(\d{1,2}) de ([A-Za-z\u00c0-\u00ff]+)\.? de (\d{4})", texto, re.I)
        if m:
            mes = _MESES.get(_sem_acento(m[2]).lower()[:3])
            if mes:
                return date(int(m[3]), mes, int(m[1]))
    except ValueError:
        return None
    return None


# Conforme testes/test_carregador.py: X/x = presenca; vazio, "-" e marca
# desconhecida = indefinido (a confirmar com o Instituto; ver qualidade_informacao.py).
_PRESENCA = {
    "p": "presente", "presente": "presente", "1": "presente", "x": "presente",
    "f": "falta", "falta": "falta", "faltou": "falta", "0": "falta",
    "j": "justificada", "justificada": "justificada",
}


def normalizar_presenca(valor):
    """Reduz as marcacoes de presenca a um dominio fechado.

    Dominio alvo: presente, falta, justificada, indefinido.
    Vazio ou marca desconhecida vira "indefinido" (a confirmar com o Instituto).
    """
    if valor is None:
        return "indefinido"
    return _PRESENCA.get(str(valor).strip().casefold(), "indefinido")
