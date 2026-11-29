# -*- coding: utf-8 -*-
"""Testes de busca.py, indice.py e carregador.py. Dados ficticios."""
import sys
import os
import unittest
from datetime import date

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
import busca
import carregador
import indice


class TestBusca(unittest.TestCase):
    def test_linear_acha_e_nao_acha(self):
        self.assertEqual(busca.busca_linear([5, 3, 9], 9), 2)
        self.assertEqual(busca.busca_linear([5, 3, 9], 7), -1)
        self.assertEqual(busca.busca_linear([], 1), -1)

    def test_binaria_acha_e_nao_acha(self):
        lista = [1, 3, 5, 7, 9, 11]
        for i, v in enumerate(lista):
            self.assertEqual(busca.busca_binaria(lista, v), i)
        self.assertEqual(busca.busca_binaria(lista, 4), -1)
        self.assertEqual(busca.busca_binaria([], 1), -1)

    def test_binaria_exige_lista_ordenada(self):
        with self.assertRaises(ValueError):
            busca.busca_binaria([3, 1, 2], 1)

    def test_binaria_sem_verificacao_continua_correta_em_lista_ordenada(self):
        lista = [1, 3, 5, 7]
        self.assertEqual(busca.busca_binaria(lista, 5, verificar_ordem=False), 2)
        self.assertEqual(busca.busca_binaria(lista, 4, verificar_ordem=False), -1)

    def test_binaria_e_linear_dao_a_mesma_resposta(self):
        lista = list(range(0, 200, 3))
        for alvo in range(-2, 205):
            self.assertEqual(busca.busca_binaria(lista, alvo) == -1,
                             busca.busca_linear(lista, alvo) == -1)

    def test_ordenacoes(self):
        entrada = [4, 2, 9, 2, 7, 1, 0, 9]
        esperado = sorted(entrada)
        for funcao in (busca.ordenacao_por_selecao, busca.ordenacao_por_insercao):
            copia = list(entrada)
            self.assertEqual(funcao(copia), esperado)
            self.assertEqual(copia, entrada)  # nao altera a original
            self.assertEqual(funcao([]), [])
            self.assertEqual(funcao([1]), [1])

    def test_ordenacao_por_insercao_e_estavel(self):
        class P:
            def __init__(self, k, ordem):
                self.k, self.ordem = k, ordem
            def __gt__(self, o):
                return self.k > o.k
            def __lt__(self, o):
                return self.k < o.k
        itens = [P(1, "a"), P(0, "b"), P(1, "c"), P(0, "d")]
        resultado = busca.ordenacao_por_insercao(itens)
        self.assertEqual([p.ordem for p in resultado], ["b", "d", "a", "c"])


class TestIndice(unittest.TestCase):
    def setUp(self):
        self.regs = [{"id": "A", "n": 1}, {"id": "B", "n": 2}, {"id": "A", "n": 3}, {"n": 4}, {"id": ""}]

    def test_indexar_agrupa_e_ignora_sem_chave(self):
        idx = indice.indexar_por_chave(self.regs, "id")
        self.assertEqual(sorted(idx), ["A", "B"])
        self.assertEqual([r["n"] for r in idx["A"]], [1, 3])

    def test_buscar_no_indice(self):
        idx = indice.indexar_por_chave(self.regs, "id")
        self.assertEqual([r["n"] for r in indice.buscar_no_indice(idx, "B")], [2])
        self.assertEqual(indice.buscar_no_indice(idx, "Z"), [])

    def test_indice_e_lista_dao_o_mesmo_resultado(self):
        idx = indice.indexar_por_chave(self.regs, "id")
        for chave in ["A", "B", "Z"]:
            self.assertEqual(indice.buscar_no_indice(idx, chave),
                             indice.buscar_em_lista(self.regs, "id", chave))


class TestCarregador(unittest.TestCase):
    def test_texto(self):
        self.assertEqual(carregador.normalizar_texto("  Ana   souza "), "ANA SOUZA")
        self.assertEqual(carregador.normalizar_texto(None), "")

    def test_datas(self):
        esperado = date(2026, 3, 5)
        for entrada in ["05/03/2026", "2026-03-05", "05-03-26", "05/03/26", "5 de março de 2026", " 05/03/2026 "]:
            self.assertEqual(carregador.normalizar_data(entrada), esperado, entrada)

    def test_datas_que_nao_convertem_viram_none(self):
        for entrada in [None, "", "03/2026", "31/02/2026", "ontem", "99/99/9999"]:
            self.assertIsNone(carregador.normalizar_data(entrada), entrada)

    def test_presenca(self):
        casos = {"P": "presente", "presente": "presente", "1": "presente", "X": "presente", "x": "presente",
                 "F": "falta", "FALTOU": "falta", "0": "falta",
                 "J": "justificada", "justificada": "justificada",
                 "": "indefinido", "-": "indefinido", None: "indefinido", "??": "indefinido"}
        for entrada, esperado in casos.items():
            self.assertEqual(carregador.normalizar_presenca(entrada), esperado, repr(entrada))

    def test_carregar_csv_com_acento_latin1_e_ponto_e_virgula(self):
        import os, tempfile
        with tempfile.TemporaryDirectory() as pasta:
            caminho = os.path.join(pasta, "x.csv")
            with open(caminho, "w", encoding="latin-1", newline="") as f:
                f.write("id;nome\nP1;José\n")
            linhas = carregador.carregar_csv(caminho, encoding="latin-1", separador=";")
            self.assertEqual(linhas, [{"id": "P1", "nome": "José"}])


if __name__ == "__main__":
    unittest.main()
