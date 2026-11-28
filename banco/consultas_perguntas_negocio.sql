-- =====================================================================
-- CONSULTAS DAS DEZ PERGUNTAS DE NEGÓCIO (RF-08) — SIRCA / Instituto Semear
-- Projeto Integrador 2026/2 — Equipe D — Ciclo 3
-- PostgreSQL. Roda sobre o banco criado e carregado pelo E2.4.
--
-- COMO USAR
--   Cada consulta começa com um bloco "p" (parâmetros). Para outro
--   trimestre ou outro participante, basta trocar as datas/código ali.
--   Período padrão: 4º trimestre de 2025 (01/10/2025 a 31/12/2025), o
--   trimestre mais recente com frequência na base carregada (a base
--   de frequência vai de 03/02/2025 a 19/12/2025).
--
-- CRITÉRIOS DE CONTAGEM DECLARADOS
--   * Atendido no trimestre (RN-05): participante com pelo menos um
--     registro com Presenca = 'presente' no período. Falta e falta
--     justificada NÃO contam como atendimento.
--   * Atendimento (PN-10): cada registro de FREQUENCIA com Presenca =
--     'presente' (um participante numa oficina numa data).
--   * Encontro (PN-03): cada data em que o participante tem registro de
--     frequência naquela oficina (a base não tem calendário de aulas).
--   * Ocupação da oficina (PN-06): participantes DISTINTOS com ao menos
--     um registro de frequência na oficina no período (premissa
--     declarada no E2.4 — não existe tabela de matrícula).
-- =====================================================================


-- ---------------------------------------------------------------------
-- PN-01 — Quantos participantes distintos foram atendidos no trimestre?
-- Critério RN-05: ao menos um registro 'presente' no período.
-- ---------------------------------------------------------------------
WITH p AS (SELECT DATE '2025-10-01' AS ini, DATE '2025-12-31' AS fim)
SELECT COUNT(DISTINCT f.Cod_Participante) AS participantes_atendidos
FROM FREQUENCIA f, p
WHERE f.Presenca = 'presente'
  AND f.Data_Frequencia BETWEEN p.ini AND p.fim;


-- ---------------------------------------------------------------------
-- PN-02 — Qual a taxa de presença de cada oficina no período?
-- Taxa = registros 'presente' / total de registros da oficina no período.
-- Faltas justificadas entram no denominador (o encontro existiu).
-- Oficinas sem nenhum registro no período aparecem com taxa NULL.
-- ---------------------------------------------------------------------
WITH p AS (SELECT DATE '2025-10-01' AS ini, DATE '2025-12-31' AS fim)
SELECT o.Cod_Oficina,
       o.Nome_da_Oficina,
       COUNT(f.Cod_Frequencia)                                          AS registros,
       COUNT(*) FILTER (WHERE f.Presenca = 'presente')                  AS presencas,
       COUNT(*) FILTER (WHERE f.Presenca = 'falta')                     AS faltas,
       COUNT(*) FILTER (WHERE f.Presenca = 'falta_justificada')         AS faltas_justificadas,
       ROUND(100.0 * COUNT(*) FILTER (WHERE f.Presenca = 'presente')
             / NULLIF(COUNT(f.Cod_Frequencia), 0), 1)                   AS taxa_presenca_pct
FROM p
CROSS JOIN OFICINA o
LEFT JOIN FREQUENCIA f
       ON f.Cod_Oficina = o.Cod_Oficina
      AND f.Data_Frequencia BETWEEN p.ini AND p.fim
GROUP BY o.Cod_Oficina, o.Nome_da_Oficina
ORDER BY taxa_presenca_pct DESC NULLS LAST, o.Cod_Oficina;


-- ---------------------------------------------------------------------
-- PN-03 — Quais participantes faltaram a três encontros consecutivos?
-- Sequência analisada por participante E por oficina, em ordem de data.
-- Conta como falta: 'falta' e 'falta_justificada' (para considerar só a
-- falta sem justificativa, troque o IN por = 'falta').
-- Técnica: "ilhas" — a diferença entre a numeração de todos os encontros
-- e a numeração só das faltas é constante dentro de uma sequência.
-- Sem filtro de período: olha todo o histórico (para restringir, ative
-- o filtro de datas no primeiro CTE).
-- ---------------------------------------------------------------------
WITH encontros AS (
    SELECT f.Cod_Participante, f.Cod_Oficina, f.Data_Frequencia,
           (f.Presenca IN ('falta', 'falta_justificada')) AS faltou,
           ROW_NUMBER() OVER (PARTITION BY f.Cod_Participante, f.Cod_Oficina
                              ORDER BY f.Data_Frequencia) AS n_encontro
    FROM FREQUENCIA f
    -- WHERE f.Data_Frequencia BETWEEN DATE '2025-10-01' AND DATE '2025-12-31'
),
faltas AS (
    SELECT e.*,
           e.n_encontro - ROW_NUMBER() OVER (PARTITION BY e.Cod_Participante, e.Cod_Oficina
                                             ORDER BY e.Data_Frequencia) AS ilha
    FROM encontros e
    WHERE e.faltou
),
sequencias AS (
    SELECT Cod_Participante, Cod_Oficina,
           COUNT(*)             AS faltas_seguidas,
           MIN(Data_Frequencia) AS de,
           MAX(Data_Frequencia) AS ate
    FROM faltas
    GROUP BY Cod_Participante, Cod_Oficina, ilha
    HAVING COUNT(*) >= 3
)
SELECT s.Cod_Participante, pa.Nome, s.Cod_Oficina, o.Nome_da_Oficina,
       s.faltas_seguidas, s.de, s.ate
FROM sequencias s
JOIN PARTICIPANTE pa ON pa.Cod_Participante = s.Cod_Participante
JOIN OFICINA      o  ON o.Cod_Oficina       = s.Cod_Oficina
ORDER BY s.faltas_seguidas DESC, pa.Nome, s.de;


-- ---------------------------------------------------------------------
-- PN-04 — Quantas famílias ativas há em cada bairro?
-- Bairro NULL (não informado na base) aparece como linha própria.
-- ---------------------------------------------------------------------
SELECT COALESCE(Bairro, '(bairro não informado)') AS bairro,
       COUNT(*)                                   AS familias_ativas
FROM FAMILIA
WHERE Situacao_Cadastral = 'ativa'
GROUP BY Bairro
ORDER BY familias_ativas DESC, bairro;


-- ---------------------------------------------------------------------
-- PN-05 — Qual o histórico completo de atendimento de um participante?
-- Junta, em ordem de data, as frequências (oficinas) e os encaminhamentos.
-- Troque o código no bloco p. A primeira consulta traz a ficha; a
-- segunda, a linha do tempo.
-- ---------------------------------------------------------------------
-- 5a. Ficha do participante e da família
WITH p AS (SELECT 'P140'::VARCHAR AS cod)
SELECT pa.Cod_Participante, pa.Nome, pa.Data_Nascimento,
       pa.Situacao_de_Matricula, pa.Data_Entrada, pa.Escola, pa.Ano_Escolar,
       fa.Cod_Familia, fa.Nome_do_Responsavel, fa.Bairro, fa.Situacao_Cadastral
FROM p
JOIN PARTICIPANTE pa ON pa.Cod_Participante = p.cod
JOIN FAMILIA      fa ON fa.Cod_Familia      = pa.Cod_Familia;

-- 5b. Linha do tempo de atendimentos
WITH p AS (SELECT 'P140'::VARCHAR AS cod)
SELECT data, tipo, descricao, situacao, detalhe
FROM (
    SELECT f.Data_Frequencia              AS data,
           'Frequência'                   AS tipo,
           f.Cod_Oficina || ' — ' || o.Nome_da_Oficina AS descricao,
           f.Presenca                     AS situacao,
           'lançado por ' || f.Registrado_Por AS detalhe
    FROM FREQUENCIA f
    JOIN OFICINA o ON o.Cod_Oficina = f.Cod_Oficina
    JOIN p ON f.Cod_Participante = p.cod
    UNION ALL
    SELECT e.Data_Encaminhamento,
           'Encaminhamento',
           e.Servico || COALESCE(' (' || e.Orgao || ')', ''),
           COALESCE(e.Situacao_do_Encaminhamento, 'não informada'),
           COALESCE('retorno: ' || e.Retorno, '')
    FROM ENCAMINHAMENTO e
    JOIN p ON e.Cod_Participante = p.cod
) h
ORDER BY data, tipo;


-- ---------------------------------------------------------------------
-- PN-06 — Quais oficinas operam com menos de 60% das vagas ocupadas?
-- Ocupação = participantes distintos com registro de frequência na
-- oficina no período (premissa do E2.4). Oficina sem nenhum registro
-- no período tem ocupação 0 e aparece no resultado.
-- ---------------------------------------------------------------------
WITH p AS (SELECT DATE '2025-10-01' AS ini, DATE '2025-12-31' AS fim),
ocupacao AS (
    SELECT o.Cod_Oficina, o.Nome_da_Oficina, o.Vagas,
           COUNT(DISTINCT f.Cod_Participante) AS ocupadas
    FROM p
    CROSS JOIN OFICINA o
    LEFT JOIN FREQUENCIA f
           ON f.Cod_Oficina = o.Cod_Oficina
          AND f.Data_Frequencia BETWEEN p.ini AND p.fim
    GROUP BY o.Cod_Oficina, o.Nome_da_Oficina, o.Vagas
)
SELECT Cod_Oficina, Nome_da_Oficina, Vagas, ocupadas,
       ROUND(100.0 * ocupadas / Vagas, 1) AS ocupacao_pct
FROM ocupacao
WHERE ocupadas < 0.6 * Vagas
ORDER BY ocupacao_pct, Cod_Oficina;


-- ---------------------------------------------------------------------
-- PN-07 — Quantos encaminhamentos foram feitos por órgão e em que
-- situação estão?
-- Uma linha por órgão, com uma coluna por situação e o total.
-- Órgão e situação NULL aparecem como "não informado".
-- ---------------------------------------------------------------------
SELECT COALESCE(Orgao, '(órgão não informado)')                              AS orgao,
       COUNT(*) FILTER (WHERE Situacao_do_Encaminhamento = 'aberto')         AS aberto,
       COUNT(*) FILTER (WHERE Situacao_do_Encaminhamento = 'em_andamento')   AS em_andamento,
       COUNT(*) FILTER (WHERE Situacao_do_Encaminhamento = 'concluido')      AS concluido,
       COUNT(*) FILTER (WHERE Situacao_do_Encaminhamento IS NULL)            AS situacao_nao_informada,
       COUNT(*)                                                              AS total
FROM ENCAMINHAMENTO
GROUP BY Orgao
ORDER BY total DESC, orgao;


-- ---------------------------------------------------------------------
-- PN-08 — Qual o valor estimado das doações recebidas por tipo, no
-- período?
-- Doações sem valor estimado (NULL) são contadas à parte, para não
-- esconder que o total está incompleto.
-- ---------------------------------------------------------------------
WITH p AS (SELECT DATE '2025-10-01' AS ini, DATE '2025-12-31' AS fim)
SELECT d.Tipo,
       COUNT(*)                                          AS doacoes,
       COALESCE(SUM(d.Valor_Estimado), 0)                AS valor_estimado_total,
       COUNT(*) FILTER (WHERE d.Valor_Estimado IS NULL)  AS doacoes_sem_valor
FROM DOACAO d, p
WHERE d.Data_Doacao BETWEEN p.ini AND p.fim
GROUP BY d.Tipo
ORDER BY valor_estimado_total DESC, d.Tipo;


-- ---------------------------------------------------------------------
-- PN-09 — Quais participantes estão sem registro de frequência há mais
-- de 30 dias?
-- Considera só participantes MATRICULADOS (desligado não deve ter
-- frequência — RN-04). Qualquer registro conta (presença ou falta).
-- Participante matriculado que nunca teve registro também aparece.
-- Data de referência = hoje. Para avaliar o fim de um trimestre,
-- troque CURRENT_DATE por uma data fixa (ex.: DATE '2025-12-31').
-- ---------------------------------------------------------------------
WITH p AS (SELECT CURRENT_DATE AS ref)
SELECT pa.Cod_Participante, pa.Nome,
       MAX(f.Data_Frequencia)                 AS ultimo_registro,
       p.ref - MAX(f.Data_Frequencia)         AS dias_sem_registro
FROM p
CROSS JOIN PARTICIPANTE pa
LEFT JOIN FREQUENCIA f
       ON f.Cod_Participante = pa.Cod_Participante
      AND f.Data_Frequencia <= p.ref
WHERE pa.Situacao_de_Matricula = 'matriculado'
GROUP BY pa.Cod_Participante, pa.Nome, p.ref
HAVING MAX(f.Data_Frequencia) IS NULL
    OR MAX(f.Data_Frequencia) < p.ref - 30
ORDER BY ultimo_registro NULLS FIRST, pa.Nome;


-- ---------------------------------------------------------------------
-- PN-10 — Quantos atendimentos foram realizados em cada mês do
-- trimestre?
-- Atendimento = registro 'presente'. Mostra também quantos
-- participantes distintos foram atendidos no mês. Meses sem registro
-- aparecem com zero (generate_series).
-- ---------------------------------------------------------------------
WITH p AS (SELECT DATE '2025-10-01' AS ini, DATE '2025-12-31' AS fim),
meses AS (
    SELECT generate_series(date_trunc('month', p.ini),
                           date_trunc('month', p.fim),
                           INTERVAL '1 month')::DATE AS mes
    FROM p
)
SELECT TO_CHAR(m.mes, 'MM/YYYY')               AS mes,
       COUNT(f.Cod_Frequencia)                 AS atendimentos,
       COUNT(DISTINCT f.Cod_Participante)      AS participantes_distintos
FROM meses m
LEFT JOIN FREQUENCIA f
       ON f.Presenca = 'presente'
      AND date_trunc('month', f.Data_Frequencia) = m.mes
GROUP BY m.mes
ORDER BY m.mes;
