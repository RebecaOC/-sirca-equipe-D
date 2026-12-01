"""
COMPONENTE UNIFICADO DE ORGANIZAÇÃO E RECUPERAÇÃO - SIRCA

Arquivo único: reúne as estruturas de dados e o menu de terminal.
Arquivos CSV esperados: participantes, famílias, doações, frequência,
oficinas e encaminhamentos. Os caminhos são solicitados ao iniciar.

Bibliotecas utilizadas: csv, datetime e módulos da biblioteca padrão typing.
Não requer estruturas.py separado, NumPy ou instalação de pacotes externos.

Opções:
1 - Listar participantes (código e nome)
2 - Buscar participante por código (dados completos + dados relacionados)
3 - Buscar participante por nome (dados completos + dados relacionados)
4 - Listar participantes em ordem alfabética
5 - Consultar pendências de importação
6 - Remover participante
7 - Desfazer última remoção
8 - Recarregar todos os CSVs
9 - Simular fila de atendimento prioritário
10 - Gerenciar encaminhamentos por pilha (LIFO)
0 - Sair
"""
import csv
import os
import unicodedata
from datetime import datetime, date


# ===== ESTRUTURAS DE DADOS INCORPORADAS (antes estavam em estruturas.py) =====
"""
Estruturas de dados do componente de organização e recuperação (E2.6).

- ListaEncadeada: guarda os registros na ordem em que chegaram.
- Pilha (LIFO): guarda o histórico de operações, para poder desfazer.
- Fila (FIFO): guarda os registros com problema, na ordem em que apareceram.
- IndicePorChave: tabela hash com encadeamento, para achar um registro pela chave.

Os dados ficam em nós encadeados (classe No). A única lista do Python usada
para guardar dados é o vetor de baldes da tabela hash, que funciona como um
array de tamanho fixo.
"""

from typing import Callable, Generic, Hashable, Iterator, List, Optional, Tuple, TypeVar

T = TypeVar("T")
K = TypeVar("K", bound=Hashable)
V = TypeVar("V")


class No(Generic[T]):
    """Nó usado pela lista, pela pilha, pela fila e pelos baldes do índice."""

    __slots__ = ("valor", "proximo")

    def __init__(self, valor: T, proximo: Optional["No[T]"] = None) -> None:
        self.valor = valor
        self.proximo = proximo


# ---------------------------------------------------------------------------
# Lista encadeada
# ---------------------------------------------------------------------------
class ListaEncadeada(Generic[T]):
    """Lista simplesmente encadeada com ponteiros para o início e para o fim."""

    def __init__(self) -> None:
        self._inicio: Optional[No[T]] = None
        self._fim: Optional[No[T]] = None
        self._tamanho = 0

    def __len__(self) -> int:
        return self._tamanho

    def __iter__(self) -> Iterator[T]:
        atual = self._inicio
        while atual is not None:
            yield atual.valor
            atual = atual.proximo

    def __repr__(self) -> str:
        return f"ListaEncadeada({list(self)!r})"

    def esta_vazia(self) -> bool:
        return self._tamanho == 0

    def inserir_inicio(self, valor: T) -> None:
        """Insere no início. O(1)."""
        novo = No(valor, self._inicio)
        self._inicio = novo
        if self._fim is None:  # a lista estava vazia
            self._fim = novo
        self._tamanho += 1

    def inserir_fim(self, valor: T) -> None:
        """Insere no fim. O(1), por causa do ponteiro _fim."""
        novo: No[T] = No(valor)
        if self._fim is None:  # a lista estava vazia
            self._inicio = novo
        else:
            self._fim.proximo = novo
        self._fim = novo
        self._tamanho += 1

    def inserir_em(self, posicao: int, valor: T) -> None:
        """Insere na posição indicada (0 = início). O(n)."""
        if posicao < 0 or posicao > self._tamanho:
            raise IndexError("posição fora da lista")
        if posicao == 0:
            self.inserir_inicio(valor)
        elif posicao == self._tamanho:
            self.inserir_fim(valor)
        else:
            anterior = self._no_na_posicao(posicao - 1)
            assert anterior is not None  # garantido por 0 < posicao < tamanho
            anterior.proximo = No(valor, anterior.proximo)
            self._tamanho += 1

    def obter(self, posicao: int) -> T:
        """Retorna o valor que está na posição indicada. O(n)."""
        if posicao < 0 or posicao >= self._tamanho:
            raise IndexError("posição fora da lista")
        no = self._no_na_posicao(posicao)
        assert no is not None  # garantido pela checagem de posicao acima
        return no.valor

    def buscar(self, condicao: Callable[[T], bool]) -> List[T]:
        """Busca sequencial: retorna todos os valores em que condicao(valor) é
        verdadeira, na ordem da lista. O(n)."""
        return [valor for valor in self if condicao(valor)]

    def remover_primeiro(
        self, condicao: Callable[[T], bool]
    ) -> Optional[Tuple[int, T]]:
        """Remove o primeiro valor em que condicao(valor) é verdadeira.

        Retorna (posicao, valor) do item removido, ou None se nenhum
        valor atender à condição. O(n).
        """
        anterior: Optional[No[T]] = None
        atual = self._inicio
        posicao = 0
        while atual is not None:
            if condicao(atual.valor):
                if anterior is None:  # removendo o primeiro nó
                    self._inicio = atual.proximo
                else:
                    anterior.proximo = atual.proximo
                if atual is self._fim:  # removendo o último nó
                    self._fim = anterior
                self._tamanho -= 1
                return posicao, atual.valor
            anterior = atual
            atual = atual.proximo
            posicao += 1
        return None

    def _no_na_posicao(self, posicao: int) -> Optional[No[T]]:
        atual = self._inicio
        for _ in range(posicao):
            assert atual is not None
            atual = atual.proximo
        return atual


# ---------------------------------------------------------------------------
# Pilha
# ---------------------------------------------------------------------------
class Pilha(Generic[T]):
    """Pilha: o último a entrar é o primeiro a sair. Todas as operações são O(1)."""

    def __init__(self) -> None:
        self._topo: Optional[No[T]] = None
        self._tamanho = 0

    def __len__(self) -> int:
        return self._tamanho

    def __repr__(self) -> str:
        return f"Pilha(tamanho={self._tamanho})"

    def esta_vazia(self) -> bool:
        return self._tamanho == 0

    def __iter__(self) -> Iterator[T]:
        """Percorre do topo para a base sem alterar a pilha."""
        atual = self._topo
        while atual is not None:
            yield atual.valor
            atual = atual.proximo

    def empilhar(self, valor: T) -> None:
        self._topo = No(valor, self._topo)
        self._tamanho += 1

    def desempilhar(self) -> T:
        if self._topo is None:
            raise IndexError("pilha vazia")
        valor = self._topo.valor
        self._topo = self._topo.proximo
        self._tamanho -= 1
        return valor

    def topo(self) -> T:
        """Mostra o valor do topo sem retirá-lo."""
        if self._topo is None:
            raise IndexError("pilha vazia")
        return self._topo.valor


# ---------------------------------------------------------------------------
# Fila
# ---------------------------------------------------------------------------
class Fila(Generic[T]):
    """Fila: o primeiro a entrar é o primeiro a sair.

    Com ponteiros para a frente e para o fim, enfileirar e desenfileirar
    são O(1).
    """

    def __init__(self) -> None:
        self._frente: Optional[No[T]] = None
        self._fim: Optional[No[T]] = None
        self._tamanho = 0

    def __len__(self) -> int:
        return self._tamanho

    def __iter__(self) -> Iterator[T]:
        """Percorre a fila da frente para o fim, sem retirar nada."""
        atual = self._frente
        while atual is not None:
            yield atual.valor
            atual = atual.proximo

    def __repr__(self) -> str:
        return f"Fila({list(self)!r})"

    def esta_vazia(self) -> bool:
        return self._tamanho == 0

    def enfileirar(self, valor: T) -> None:
        novo: No[T] = No(valor)
        if self._fim is None:  # a fila estava vazia
            self._frente = novo
        else:
            self._fim.proximo = novo
        self._fim = novo
        self._tamanho += 1

    def desenfileirar(self) -> T:
        if self._frente is None:
            raise IndexError("fila vazia")
        valor = self._frente.valor
        self._frente = self._frente.proximo
        if self._frente is None:  # a fila ficou vazia
            self._fim = None
        self._tamanho -= 1
        return valor

    def frente(self) -> T:
        """Mostra o valor da frente sem retirá-lo."""
        if self._frente is None:
            raise IndexError("fila vazia")
        return self._frente.valor


# ---------------------------------------------------------------------------
# Índice por chave (tabela hash)
# ---------------------------------------------------------------------------
_AUSENTE = object()  # marcador para diferenciar "chave não existe" de valor None


class IndicePorChave(Generic[K, V]):
    """Tabela hash com encadeamento separado.

    Cada posição do vetor (balde) guarda uma cadeia de nós com pares
    (chave, valor). Chaves diferentes que caem na mesma posição (colisão)
    ficam na mesma cadeia. Inserir, buscar e remover custam O(1) em média.
    Quando a ocupação passa de 75%, o vetor dobra de tamanho e as chaves
    são redistribuídas.
    """

    CAPACIDADE_INICIAL = 8
    OCUPACAO_MAXIMA = 0.75

    def __init__(self, capacidade: int = CAPACIDADE_INICIAL) -> None:
        if capacidade < 1:
            raise ValueError("capacidade inicial deve ser pelo menos 1")
        self._capacidade = capacidade
        self._baldes: List[Optional[No[Tuple[K, V]]]] = [None] * self._capacidade
        self._tamanho = 0
        # Comparações de chave feitas pela última chamada a buscar() (RF-04).
        self.comparacoes_ultima_busca = 0

    def __len__(self) -> int:
        return self._tamanho

    def __contains__(self, chave: K) -> bool:
        return self.contem(chave)

    def __repr__(self) -> str:
        return f"IndicePorChave(tamanho={self._tamanho}, capacidade={self._capacidade})"

    def _posicao(self, chave: K) -> int:
        """Função hash polinomial: transforma a chave em uma posição do vetor."""
        h = 0
        for caractere in str(chave):
            h = (h * 31 + ord(caractere)) % self._capacidade
        return h

    def inserir(self, chave: K, valor: V) -> bool:
        """Associa o valor à chave.

        Retorna True se a chave era nova. Se a chave já existia, substitui
        o valor e retorna False.
        """
        posicao = self._posicao(chave)
        atual = self._baldes[posicao]
        while atual is not None:
            if atual.valor[0] == chave:
                atual.valor = (chave, valor)
                return False
            atual = atual.proximo
        self._baldes[posicao] = No((chave, valor), self._baldes[posicao])
        self._tamanho += 1
        if self._tamanho / self._capacidade > self.OCUPACAO_MAXIMA:
            self._redimensionar(self._capacidade * 2)
        return True

    def buscar(self, chave: K, padrao: Optional[V] = None) -> Optional[V]:
        """Retorna o valor da chave, ou `padrao` se a chave não existir."""
        atual = self._baldes[self._posicao(chave)]
        comparacoes = 0
        while atual is not None:
            comparacoes += 1
            if atual.valor[0] == chave:
                self.comparacoes_ultima_busca = comparacoes
                return atual.valor[1]
            atual = atual.proximo
        self.comparacoes_ultima_busca = comparacoes
        return padrao

    def contem(self, chave: K) -> bool:
        return self.buscar(chave, _AUSENTE) is not _AUSENTE  # type: ignore[arg-type]

    def remover(self, chave: K) -> Optional[V]:
        """Remove a chave e retorna o valor dela, ou None se ela não existir."""
        posicao = self._posicao(chave)
        anterior: Optional[No[Tuple[K, V]]] = None
        atual = self._baldes[posicao]
        while atual is not None:
            if atual.valor[0] == chave:
                if anterior is None:
                    self._baldes[posicao] = atual.proximo
                else:
                    anterior.proximo = atual.proximo
                self._tamanho -= 1
                return atual.valor[1]
            anterior = atual
            atual = atual.proximo
        return None

    def chaves(self) -> Iterator[K]:
        """Percorre todas as chaves (sem ordem definida)."""
        for balde in self._baldes:
            atual = balde
            while atual is not None:
                yield atual.valor[0]
                atual = atual.proximo

    def _redimensionar(self, nova_capacidade: int) -> None:
        baldes_antigos = self._baldes
        self._capacidade = nova_capacidade
        self._baldes = [None] * nova_capacidade
        self._tamanho = 0
        for balde in baldes_antigos:
            atual = balde
            while atual is not None:
                chave, valor = atual.valor
                self.inserir(chave, valor)
                atual = atual.proximo


# ---------------------------------------------------------------------------
# Fila com prioridade (RF-03 / RN-06)
# ---------------------------------------------------------------------------
class FilaComPrioridade(Generic[T]):
    """Fila de atendimento com prioridade legal.

    Mantém duas filas FIFO: a dos prioritários e a dos demais. Quem tem
    prioridade é chamado antes de todos os não prioritários, mas continua
    atrás dos prioritários que chegaram antes. Dentro de cada grupo vale a
    ordem de chegada. Enfileirar e chamar são O(1).
    """

    def __init__(self) -> None:
        self._prioritarios: Fila[T] = Fila()
        self._comuns: Fila[T] = Fila()

    def __len__(self) -> int:
        return len(self._prioritarios) + len(self._comuns)

    def __iter__(self) -> Iterator[T]:
        """Ordem em que as pessoas seriam chamadas, sem retirar ninguém."""
        yield from self._prioritarios
        yield from self._comuns

    def esta_vazia(self) -> bool:
        return len(self) == 0

    def enfileirar(self, valor: T, prioritario: bool = False) -> None:
        if prioritario:
            self._prioritarios.enfileirar(valor)
        else:
            self._comuns.enfileirar(valor)

    def desenfileirar(self) -> T:
        if not self._prioritarios.esta_vazia():
            return self._prioritarios.desenfileirar()
        return self._comuns.desenfileirar()  # levanta IndexError se vazia

    def frente(self) -> T:
        if not self._prioritarios.esta_vazia():
            return self._prioritarios.frente()
        return self._comuns.frente()


# ---------------------------------------------------------------------------
# Coleção ordenada com busca binária (RF-05)
# ---------------------------------------------------------------------------
def ordenar_por_merge(itens: List[T], chave: Callable[[T], str]) -> List[T]:
    """Merge sort estável, O(n log n). Não usa sorted() nem list.sort()."""
    if len(itens) <= 1:
        return list(itens)
    meio = len(itens) // 2
    esquerda = ordenar_por_merge(itens[:meio], chave)
    direita = ordenar_por_merge(itens[meio:], chave)
    resultado: List[T] = []
    i = j = 0
    while i < len(esquerda) and j < len(direita):
        if chave(direita[j]) < chave(esquerda[i]):
            resultado.append(direita[j])
            j += 1
        else:  # empate: mantém a esquerda primeiro (estável)
            resultado.append(esquerda[i])
            i += 1
    resultado.extend(esquerda[i:])
    resultado.extend(direita[j:])
    return resultado


class ColecaoOrdenada(Generic[T]):
    """Coleção ordenada por uma chave de texto, com busca binária.

    Os itens ficam em um array (lista do Python usada só como vetor
    indexável, necessário para a busca binária). A coleção é ordenada antes
    da busca sempre que entrou item novo, então o resultado não depende da
    ordem de cadastro. Se vários itens têm a mesma chave, todos são devolvidos.
    """

    def __init__(self, chave: Callable[[T], str]) -> None:
        self._chave = chave
        self._itens: List[T] = []
        self._ordenada = True
        self.comparacoes_ultima_busca = 0

    def __len__(self) -> int:
        return len(self._itens)

    def __iter__(self) -> Iterator[T]:
        self._garantir_ordem()
        return iter(self._itens)

    def adicionar(self, item: T) -> None:
        self._itens.append(item)
        self._ordenada = False

    def ordenar(self) -> None:
        """Ordena agora, se houver item novo (útil para medir só a busca)."""
        self._garantir_ordem()

    def _garantir_ordem(self) -> None:
        if not self._ordenada:
            self._itens = ordenar_por_merge(self._itens, self._chave)
            self._ordenada = True

    def buscar(self, chave: str) -> List[T]:
        """Retorna todos os itens com a chave informada (lista vazia se não houver).

        Busca binária pela primeira ocorrência e depois varre os vizinhos
        iguais. O(log n + k), com k = número de correspondentes.
        """
        self._garantir_ordem()
        comparacoes = 0
        baixo, alto = 0, len(self._itens)
        while baixo < alto:  # primeira posição com chave >= procurada
            meio = (baixo + alto) // 2
            comparacoes += 1
            if self._chave(self._itens[meio]) < chave:
                baixo = meio + 1
            else:
                alto = meio
        encontrados: List[T] = []
        posicao = baixo
        while posicao < len(self._itens):
            comparacoes += 1
            if self._chave(self._itens[posicao]) != chave:
                break
            encontrados.append(self._itens[posicao])
            posicao += 1
        self.comparacoes_ultima_busca = comparacoes
        return encontrados

# ===== FUNCIONALIDADES DO TERMINAL =====


# ---------------------------------------------------------------------------
# Leitura e normalização dos CSVs
# ---------------------------------------------------------------------------
def limpar(valor):
    return "" if valor is None else str(valor).strip()


def normalizar_cabecalho(texto):
    texto = limpar(texto).replace("\\ufeff", "")
    texto = unicodedata.normalize("NFD", texto)
    texto = "".join(c for c in texto if unicodedata.category(c) != "Mn")
    return "".join(c for c in texto.casefold() if c.isalnum())


def detectar_delimitador(amostra):
    primeira = next((linha for linha in amostra.splitlines() if linha.strip()), "")
    return ";" if primeira.count(";") >= primeira.count(",") else ","


def ler_csv(caminho):
    """Lê CSV com ; ou , e tenta UTF-8-BOM antes de Latin-1."""
    try:
        with open(caminho, "r", encoding="utf-8-sig", newline="") as arq:
            conteudo = arq.read()
    except UnicodeDecodeError:
        with open(caminho, "r", encoding="latin-1", newline="") as arq:
            conteudo = arq.read()
    if not conteudo.strip():
        return [], []
    delimitador = detectar_delimitador(conteudo)
    leitor = csv.DictReader(conteudo.splitlines(), delimiter=delimitador)
    if not leitor.fieldnames:
        return [], []
    cabecalhos = [limpar(c) for c in leitor.fieldnames]
    registros = []
    for linha in leitor:
        if not any(limpar(v) for v in linha.values()):
            continue
        registro = {}
        for campo_original in leitor.fieldnames:
            campo = limpar(campo_original)
            registro[campo] = limpar(linha.get(campo_original, ""))
        registros.append(registro)
    return registros, cabecalhos


def obter(registro, *nomes):
    mapa = {normalizar_cabecalho(k): v for k, v in registro.items()}
    for nome in nomes:
        chave = normalizar_cabecalho(nome)
        if chave in mapa:
            return limpar(mapa[chave])
    return ""


def chave_registro(registro, aliases):
    return obter(registro, *aliases)


ALIASES = {
    "codigo_participante": ("Cod_Participante", "Cod Participante", "Cod", "Codigo", "Código", "Participante"),
    "codigo_familia": ("Cod_Familia", "Cod Familia", "Codigo_Familia", "Código Família"),
    "codigo_oficina": ("Cod_Oficina", "Cod Oficina", "Codigo_Oficina", "Código Oficina"),
}


class BaseCSV:
    def __init__(self):
        self.dados = {
            "participantes": [], "familias": [], "doacoes": [],
            "frequencia": [], "oficinas": [], "encaminhamentos": []
        }
        self.caminhos = {}
        self.cabecalhos = {}
        self.filas_encaminhamentos = {}
        self.pendencias = Fila()
        self.registros_participantes = ListaEncadeada()
        self.indice_participantes = IndicePorChave()
        self.indice_nome = ColecaoOrdenada(lambda p: normalizar_nome(obter(p, "Nome")))
        self.historico = Pilha()

    def carregar_arquivo(self, categoria, caminho):
        registros, campos = ler_csv(caminho)
        self.dados[categoria] = registros
        self.caminhos[categoria] = caminho
        self.cabecalhos[categoria] = campos
        return len(registros), campos

    def carregar_todos(self, caminhos):
        self.dados = {k: [] for k in self.dados}
        self.caminhos = {}
        self.cabecalhos = {}
        self.filas_encaminhamentos = {}
        self.pendencias = Fila()
        self.registros_participantes = ListaEncadeada()
        self.indice_participantes = IndicePorChave()
        self.indice_nome = ColecaoOrdenada(lambda p: normalizar_nome(obter(p, "Nome")))
        self.historico = Pilha()
        resumo = {}
        for categoria, caminho in caminhos.items():
            if not caminho:
                resumo[categoria] = 0
                continue
            try:
                quantidade, _ = self.carregar_arquivo(categoria, caminho)
                resumo[categoria] = quantidade
            except (OSError, csv.Error, UnicodeError, ValueError) as erro:
                print(f"Aviso: não foi possível carregar {categoria}: {erro}")
                self.dados[categoria] = []
                resumo[categoria] = 0
        self._montar_indices()
        self._montar_filas_encaminhamentos()
        return resumo

    def _montar_indices(self):
        vistos = set()
        for registro in self.dados["participantes"]:
            codigo = chave_registro(registro, ALIASES["codigo_participante"])
            nome = obter(registro, "Nome", "Nome Participante")
            if not codigo or not nome:
                self.pendencias.enfileirar((registro, "Participante sem código ou nome"))
                continue
            registro["__codigo_participante"] = codigo
            registro["__nome_participante"] = nome
            if codigo in vistos:
                self.pendencias.enfileirar((registro, "Código de participante duplicado: " + codigo))
                continue
            vistos.add(codigo)
            self.registros_participantes.inserir_fim(registro)
            self.indice_participantes.inserir(codigo, registro)
            self.indice_nome.adicionar(registro)
        self.indice_nome.ordenar()

    def _montar_filas_encaminhamentos(self):
        """Cria uma fila FIFO por participante, preservando a ordem do CSV."""
        self.filas_encaminhamentos = {}
        for registro in self.dados.get("encaminhamentos", []):
            codigo = chave_registro(registro, ALIASES["codigo_participante"])
            if not codigo:
                self.pendencias.enfileirar((registro, "Encaminhamento sem código de participante"))
                continue
            fila = self.filas_encaminhamentos.setdefault(codigo, Fila())
            fila.enfileirar(registro)

    def adicionar_encaminhamento(self, codigo, registro):
        """Adiciona encaminhamento ao fim da fila e à coleção em memória."""
        pessoa = self.buscar_codigo(codigo)
        if pessoa is None:
            return False
        campo_codigo = next((c for c in registro if normalizar_cabecalho(c) in
                             {normalizar_cabecalho(x) for x in ALIASES["codigo_participante"]}), None)
        if campo_codigo is None:
            campo_codigo = (self.cabecalhos.get("encaminhamentos") or ["Cod_Participante"])[0]
        registro[campo_codigo] = codigo
        self.dados["encaminhamentos"].append(registro)
        self.filas_encaminhamentos.setdefault(codigo, Fila()).enfileirar(registro)
        return True

    def concluir_proximo_encaminhamento(self, codigo):
        """Retira da fila o encaminhamento mais antigo (FIFO)."""
        fila = self.filas_encaminhamentos.get(limpar(codigo))
        if fila is None or fila.esta_vazia():
            return None
        registro = fila.desenfileirar()
        for i in range(len(self.dados["encaminhamentos"]) - 1, -1, -1):
            if self.dados["encaminhamentos"][i] is registro:
                self.dados["encaminhamentos"].pop(i)
                break
        if fila.esta_vazia():
            self.filas_encaminhamentos.pop(limpar(codigo), None)
        return registro

    def salvar_encaminhamentos(self):
        """Persiste no CSV os encaminhamentos ainda ativos."""
        caminho = self.caminhos.get("encaminhamentos")
        if not caminho:
            return False
        campos = self.cabecalhos.get("encaminhamentos") or []
        if not campos and self.dados["encaminhamentos"]:
            campos = list(self.dados["encaminhamentos"][0].keys())
        if not campos:
            return False
        with open(caminho, "w", encoding="utf-8-sig", newline="") as arquivo:
            escritor = csv.DictWriter(arquivo, fieldnames=campos, delimiter=";", extrasaction="ignore")
            escritor.writeheader()
            escritor.writerows(self.dados["encaminhamentos"])
        return True

    def buscar_codigo(self, codigo):
        return self.indice_participantes.buscar(limpar(codigo))

    def buscar_nome(self, nome):
        procurado = normalizar_nome(nome)
        if not procurado:
            return []
        # A coleção ordenada é indexada pela forma normalizada do nome.
        return self.indice_nome.buscar(procurado)

    def remover(self, codigo):
        registro = self.indice_participantes.remover(limpar(codigo))
        if registro is None:
            return None
        pos = self.registros_participantes.remover_primeiro(lambda r: r is registro)
        posicao = pos[0] if pos else 0
        self.historico.empilhar(("remover", registro, posicao))
        return registro

    def desfazer_remocao(self):
        if self.historico.esta_vazia():
            return False
        operacao, registro, posicao = self.historico.desempilhar()
        if operacao != "remover":
            return False
        codigo = registro.get("__codigo_participante", "")
        if self.indice_participantes.buscar(codigo) is not None:
            return False
        self.registros_participantes.inserir_em(posicao, registro)
        self.indice_participantes.inserir(codigo, registro)
        self.indice_nome.adicionar(registro)
        self.indice_nome.ordenar()
        return True


def normalizar_nome(texto):
    texto = unicodedata.normalize("NFD", limpar(texto).casefold())
    return "".join(c for c in texto if unicodedata.category(c) != "Mn").strip()


# ---------------------------------------------------------------------------
# Associação dos CSVs: participante -> família/doações/frequência/
# encaminhamentos; frequência -> oficina. Usa códigos relacionados.
# ---------------------------------------------------------------------------
def registros_relacionados(base, participante):
    cod_p = participante.get("__codigo_participante", "")
    cod_f = chave_registro(participante, ALIASES["codigo_familia"])
    relacionados = {}

    relacionados["Família"] = [
        r for r in base.dados["familias"]
        if cod_f and chave_registro(r, ALIASES["codigo_familia"]) == cod_f
    ]

    relacionados["Doações"] = [
        r for r in base.dados["doacoes"]
        if (cod_p and chave_registro(r, ALIASES["codigo_participante"]) == cod_p)
        or (cod_f and chave_registro(r, ALIASES["codigo_familia"]) == cod_f)
    ]

    relacionados["Frequência"] = [
        r for r in base.dados["frequencia"]
        if cod_p and chave_registro(r, ALIASES["codigo_participante"]) == cod_p
    ]

    relacionados["Encaminhamentos"] = [
        r for r in base.dados["encaminhamentos"]
        if cod_p and chave_registro(r, ALIASES["codigo_participante"]) == cod_p
    ]

    codigos_oficinas = set(
        chave_registro(r, ALIASES["codigo_oficina"])
        for r in relacionados["Frequência"]
        if chave_registro(r, ALIASES["codigo_oficina"])
    )
    relacionados["Oficinas"] = [
        r for r in base.dados["oficinas"]
        if (chave_registro(r, ALIASES["codigo_oficina"]) in codigos_oficinas)
        or (cod_p and chave_registro(r, ALIASES["codigo_participante"]) == cod_p)
    ]
    return relacionados


def imprimir_registro(titulo, registro):
    print("\n" + titulo)
    print("-" * min(72, max(30, len(titulo) + 4)))
    for campo, valor in registro.items():
        if campo.startswith("__"):
            continue
        print(f"{campo}: {valor if limpar(valor) else 'Não informado'}")


def exibir_participante_completo(base, participante):
    imprimir_registro("DADOS DO PARTICIPANTE", participante)
    relacionados = registros_relacionados(base, participante)
    nomes_individuais = {
        "Família": "Família", "Doações": "Doação", "Frequência": "Registro de frequência",
        "Encaminhamentos": "Encaminhamento", "Oficinas": "Oficina"
    }
    for secao, registros in relacionados.items():
        print(f"\n{secao.upper()} ({len(registros)} registro(s))")
        print("=" * 62)
        if not registros:
            print("Nenhum registro relacionado encontrado.")
        else:
            for i, registro in enumerate(registros, 1):
                imprimir_registro(f"{nomes_individuais[secao]} {i}", registro)


def exibir_resumo(participante, numero=None):
    prefixo = f"{numero}. " if numero is not None else ""
    print(f"{prefixo}{participante.get('__codigo_participante', '')} - {participante.get('__nome_participante', '')}")


def listar_participantes(base):
    print("\n=== PARTICIPANTES ===")
    if len(base.registros_participantes) == 0:
        print("Nenhum participante carregado.")
        return
    for i, p in enumerate(base.registros_participantes, 1):
        exibir_resumo(p, i)
    print(f"\nTotal: {len(base.registros_participantes)} participante(s)")


def buscar_por_codigo(base):
    codigo = input("Código do participante: ").strip()
    p = base.buscar_codigo(codigo)
    if p is None:
        print("Participante não encontrado.")
    else:
        exibir_participante_completo(base, p)


def buscar_por_nome(base):
    nome = input("Nome do participante: ").strip()
    encontrados = base.buscar_nome(nome)
    if not encontrados:
        print("Participante não encontrado.")
        return
    print(f"\nResultado(s): {len(encontrados)}")
    for p in encontrados:
        exibir_participante_completo(base, p)


def gerenciar_encaminhamentos(base):
    print("\n=== GERENCIAMENTO DE ENCAMINHAMENTOS (FILA FIFO) ===")
    codigo = input("Código do participante: ").strip()
    participante = base.buscar_codigo(codigo)
    if participante is None:
        print("Participante não encontrado.")
        return
    while True:
        fila = base.filas_encaminhamentos.get(codigo)
        quantidade = len(fila) if fila else 0
        print(f"\nParticipante: {participante.get('__nome_participante', '')} ({codigo})")
        print(f"Encaminhamentos na fila: {quantidade}")
        print("1 - Visualizar fila (mais antigo primeiro)")
        print("2 - Adicionar novo encaminhamento (enfileirar)")
        print("3 - Concluir/remover o mais antigo (desenfileirar)")
        print("0 - Voltar ao menu principal")
        opcao = input("Escolha: ").strip()

        if opcao == "1":
            if not fila or fila.esta_vazia():
                print("Não há encaminhamentos para este participante.")
            else:
                for posicao, registro in enumerate(fila, 1):
                    imprimir_registro(f"FILA - POSIÇÃO {posicao}", registro)
        elif opcao == "2":
            campos = base.cabecalhos.get("encaminhamentos", [])
            if not campos:
                print("Não foi possível identificar as colunas. Informe primeiro um CSV de encaminhamentos com cabeçalho.")
                continue
            novo = {}
            print("Preencha os dados do novo encaminhamento. O código do participante será preenchido automaticamente.")
            for campo in campos:
                if normalizar_cabecalho(campo) in {normalizar_cabecalho(x) for x in ALIASES["codigo_participante"]}:
                    novo[campo] = codigo
                else:
                    novo[campo] = input(f"{campo}: ").strip()
            if base.adicionar_encaminhamento(codigo, novo):
                if base.salvar_encaminhamentos():
                    print("Encaminhamento adicionado ao fim da fila e salvo no CSV.")
                else:
                    print("Encaminhamento adicionado à fila em memória, mas não foi possível salvar no CSV.")
            else:
                print("Não foi possível adicionar o encaminhamento.")
        elif opcao == "3":
            removido = base.concluir_proximo_encaminhamento(codigo)
            if removido is None:
                print("A fila está vazia. Não há encaminhamento para concluir.")
            elif base.salvar_encaminhamentos():
                print("Encaminhamento mais antigo desenfileirado e removido do CSV:")
                imprimir_registro("ENCAMINHAMENTO CONCLUÍDO", removido)
            else:
                print("Encaminhamento desenfileirado em memória, mas não foi possível salvar a alteração no CSV.")
        elif opcao == "0":
            break
        else:
            print("Opção inválida.")


def pedir_caminhos():
    print("\nInforme o caminho de cada CSV. Pressione Enter para pular um arquivo opcional.")
    print("O CSV de participantes é obrigatório.")
    categorias = [
        ("participantes", "CSV de cadastro de PARTICIPANTES"),
        ("familias", "CSV de cadastro de FAMÍLIAS"),
        ("doacoes", "CSV de DOAÇÕES"),
        ("frequencia", "CSV de FREQUÊNCIA"),
        ("oficinas", "CSV de OFICINAS"),
        ("encaminhamentos", "CSV de ENCAMINHAMENTOS"),
    ]
    caminhos = {}
    for chave, rotulo in categorias:
        padrao = {
            "participantes": "Participantes.csv", "familias": "Familias.csv",
            "doacoes": "Doacoes.csv", "frequencia": "Frequencia.csv",
            "oficinas": "Oficina.csv", "encaminhamentos": "Encaminhamento.csv"
        }[chave]
        valor = input(f"{rotulo} [{padrao}]: ").strip().strip('"')
        caminhos[chave] = valor or (padrao if chave == "participantes" or os.path.exists(padrao) else "")
    if not caminhos["participantes"]:
        raise ValueError("É necessário informar o CSV de participantes.")
    return caminhos


def mostrar_menu():
    print("\n" + "=" * 62)
    print("COMPONENTE UNIFICADO DE ORGANIZAÇÃO E RECUPERAÇÃO - SIRCA")
    print("=" * 62)
    print("1 - Listar participantes (somente código e nome)")
    print("2 - Buscar por código (dados completos e registros relacionados)")
    print("3 - Buscar por nome (dados completos e registros relacionados)")
    print("4 - Listar participantes em ordem alfabética")
    print("5 - Consultar pendências de importação")
    print("6 - Remover participante")
    print("7 - Desfazer última remoção")
    print("8 - Recarregar todos os CSVs")
    print("9 - Simular fila de atendimento prioritário")
    print("10 - Gerenciar encaminhamentos com pilha (LIFO)")
    print("0 - Sair")
    print("=" * 62)


def executar_terminal():
    base = BaseCSV()
    try:
        caminhos = pedir_caminhos()
        resumo = base.carregar_todos(caminhos)
    except (OSError, ValueError, csv.Error) as erro:
        print(f"Erro na carga inicial: {erro}")
        return

    print("\n=== RESUMO DA IMPORTAÇÃO ===")
    for categoria, quantidade in resumo.items():
        print(f"{categoria.capitalize()}: {quantidade} registro(s)")
    print(f"Participantes válidos indexados: {len(base.registros_participantes)}")

    while True:
        mostrar_menu()
        opcao = input("Escolha uma opção: ").strip()
        if opcao == "1":
            listar_participantes(base)
        elif opcao == "2":
            buscar_por_codigo(base)
        elif opcao == "3":
            buscar_por_nome(base)
        elif opcao == "4":
            print("\n=== PARTICIPANTES EM ORDEM ALFABÉTICA ===")
            for i, p in enumerate(base.indice_nome, 1):
                exibir_resumo(p, i)
        elif opcao == "5":
            print("\n=== PENDÊNCIAS ===")
            if base.pendencias.esta_vazia():
                print("Nenhuma pendência encontrada.")
            else:
                for i, (registro, motivo) in enumerate(base.pendencias, 1):
                    print(f"{i}. {motivo} | {registro}")
        elif opcao == "6":
            codigo = input("Código do participante a remover: ").strip()
            removido = base.remover(codigo)
            if removido is None:
                print("Participante não encontrado.")
            else:
                print("Participante removido da lista de trabalho.")
                exibir_participante_completo(base, removido)
        elif opcao == "7":
            print("Remoção desfeita." if base.desfazer_remocao() else "Não há remoção para desfazer.")
        elif opcao == "8":
            try:
                caminhos = pedir_caminhos()
                resumo = base.carregar_todos(caminhos)
                print("CSVs recarregados:")
                for categoria, quantidade in resumo.items():
                    print(f"{categoria.capitalize()}: {quantidade}")
            except (OSError, ValueError, csv.Error) as erro:
                print(f"Erro ao recarregar: {erro}")
        elif opcao == "9":
            fila = FilaComPrioridade()
            print("Informe códigos; Enter vazio encerra a inclusão.")
            while True:
                codigo = input("Código: ").strip()
                if not codigo:
                    break
                pessoa = base.buscar_codigo(codigo)
                if pessoa is None:
                    print("Código não encontrado.")
                    continue
                prioridade = input("Atendimento prioritário? (s/n): ").strip().casefold() == "s"
                fila.enfileirar(pessoa, prioritario=prioridade)
                print("Adicionado à fila.")
            print("\nORDEM DE ATENDIMENTO")
            posicao = 1
            while not fila.esta_vazia():
                pessoa = fila.desenfileirar()
                exibir_resumo(pessoa, posicao)
                posicao += 1
            if posicao == 1:
                print("Fila vazia.")
        elif opcao == "10":
            gerenciar_encaminhamentos(base)
        elif opcao == "0":
            print("Programa encerrado.")
            break
        else:
            print("Opção inválida.")


if __name__ == "__main__":
    executar_terminal()
