# Medição de desempenho (E3.4)

Rodar a partir da raiz do repositório, com Python 3.

## Rápido, sem dados reais (2 segundos)
    python componente/medicao/executar_medicao.py
Compara busca linear x binária, ordenação por seleção x inserção x `sorted()`, e a busca de participante
do SIRCA por código (índice hash, RF-04) e por nome (busca binária, RF-05). Só dados fictícios.

## Medição completa do relatório E3.4 (35 repetições, 5 descartadas)
Rodar de dentro de `componente/medicao/` (não use `python -I`; não use o computador durante a medição):

| Script | Gera | Precisa de |
|---|---|---|
| `E3_medicao_estruturas.py chaves_frequencia.csv` | `resultados_medicao.csv`, `custos_preparatorios.csv` | `chaves_frequencia.csv` |
| `E3_medicao_ordenacao.py chaves_frequencia.csv` | `ordenacao_propria.csv` | `chaves_frequencia.csv`, `src/ordenacao.py` |
| `E3_medicao_componente.py chaves_frequencia.csv` | `resultados_componente.csv`, `custos_componente.csv` | `chaves_frequencia.csv` |
| `E3_medicao_nomes.py [n_V2]` | `resultados_nomes.csv`, `custos_nomes.csv` | nada (nomes fictícios) |

`chaves_frequencia.csv` (colunas `cod_participante,cod_oficina,data_frequencia`, uma linha por frequência aceita
na carga) é extraído da base real e **não é publicado** (Dossiê §7 / LGPD). Quem tiver acesso à base gera o arquivo
com a consulta de frequências do banco e roda os scripts; os resultados (`*.csv`) só têm tempos e podem ser publicados.

Método: `time.perf_counter`, semente 20262, mediana/mínimo/máximo em ms. Volumes V1 1.000, V2 = base carregada,
V3 10.000, V4 50.000, V5 100.000. A ordenação por inserção própria só é medida em V1 a V3 (leva minutos por repetição
em V4 e V5).
