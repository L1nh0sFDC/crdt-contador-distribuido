"""
crdt.py — Conflict-free Replicated Data Types (CRDTs)
========================================================

Implementa duas estruturas CRDT clássicas para consistência eventual
em sistemas distribuídos de alta disponibilidade (categoria AP do
teorema CAP):

- PNCounter (Positive-Negative Counter): contador distribuído que
  suporta incremento e decremento concorrente sem coordenação central.
- ORSet (Observed-Remove Set): conjunto distribuído que suporta
  adição e remoção concorrente — diferente do G-Set (só cresce) e do
  2P-Set (remoção é permanente e impede readicionar o elemento).

Ambas implementam a interface CvRDT (Convergent Replicated Data Type):
merge() é comutativa, associativa e idempotente. Essas três
propriedades matemáticas — não coordenação, não locks — são o que
garante convergência forte entre réplicas, independente da ordem ou
da duplicação de mensagens de sincronização.
"""

from __future__ import annotations
import uuid
from typing import Hashable


class PNCounter:
    """Contador distribuído livre de conflitos.

    Cada nó mantém dois mapas independentes: `p` (incrementos por nó)
    e `n` (decrementos por nó). O valor do contador é sum(p) - sum(n).
    Cada mapa é, isoladamente, um G-Counter (Grow-only Counter): só
    cresce, nunca diminui — essa é a invariante que faz merge() por
    max() funcionar corretamente.
    """

    def __init__(self, node_id: str):
        self.node_id = node_id
        self.p: dict[str, int] = {}
        self.n: dict[str, int] = {}

    def increment(self, amount: int = 1) -> None:
        if amount <= 0:
            raise ValueError(
                "increment() exige amount > 0. Um G-Counter é monotonicamente "
                "crescente por definição — um valor negativo quebraria essa "
                "invariante e corromperia a convergência do merge() (que "
                "assume que os contadores por nó só aumentam)."
            )
        self.p[self.node_id] = self.p.get(self.node_id, 0) + amount

    def decrement(self, amount: int = 1) -> None:
        if amount <= 0:
            raise ValueError("decrement() exige amount > 0 (mesmo motivo do increment).")
        self.n[self.node_id] = self.n.get(self.node_id, 0) + amount

    def value(self) -> int:
        return sum(self.p.values()) - sum(self.n.values())

    def merge(self, other: "PNCounter") -> None:
        """merge() é comutativa, associativa e idempotente porque max()
        tem essas três propriedades. Como cada contador por nó só
        cresce (ver increment/decrement), pegar o máximo por nó nunca
        perde informação — mesmo que a mensagem de merge chegue fora
        de ordem ou duplicada."""
        for node, count in other.p.items():
            self.p[node] = max(self.p.get(node, 0), count)
        for node, count in other.n.items():
            self.n[node] = max(self.n.get(node, 0), count)

    def state(self) -> dict:
        """Estado interno completo. Usado para provar convergência REAL
        entre réplicas — dois nós podem ter o mesmo value() por
        coincidência numérica sem ter o mesmo estado interno; state()
        não mente."""
        return {"p": dict(self.p), "n": dict(self.n)}

    def __eq__(self, other: object) -> bool:
        return isinstance(other, PNCounter) and self.state() == other.state()

    def __repr__(self) -> str:
        return f"PNCounter(node={self.node_id!r}, value={self.value()})"


class ORSet:
    """Conjunto distribuído livre de conflitos com suporte a remoção.

    Cada add() gera uma tag única (UUID) associada ao elemento. Um
    remove() não apaga a entrada: move as tags OBSERVADAS localmente
    para um conjunto de tombstones (`removes`). Um elemento pertence
    ao conjunto se, e somente se, existir alguma tag de adição que
    ainda não esteja marcada como removida.

    Por que isso resolve o problema do 2P-Set: no 2P-Set, remover um
    elemento o bane para sempre (a remoção é permanente e global). No
    OR-Set, cada add() cria uma tag NOVA — então remover e depois
    readicionar o "mesmo" elemento gera uma tag que nunca foi vista
    como removida, permitindo a readição. É semântica "add-wins":
    numa disputa entre add e remove concorrentes sobre a mesma tag, o
    add vence porque a remoção só afeta tags que ela observou.
    """

    def __init__(self, node_id: str):
        self.node_id = node_id
        self.adds: dict[Hashable, set[str]] = {}
        self.removes: set[str] = set()

    def add(self, element: Hashable) -> None:
        tag = f"{self.node_id}:{uuid.uuid4()}"
        self.adds.setdefault(element, set()).add(tag)

    def remove(self, element: Hashable) -> None:
        """Marca como removidas apenas as tags JÁ OBSERVADAS localmente
        para esse elemento. CRDTs não podem remover o que ainda não
        viram — não existe uma "remoção universal" sem causalidade."""
        tags = self.adds.get(element, set())
        self.removes |= tags

    def contains(self, element: Hashable) -> bool:
        tags = self.adds.get(element, set())
        return len(tags - self.removes) > 0

    def value(self) -> set:
        return {el for el in self.adds if self.contains(el)}

    def merge(self, other: "ORSet") -> None:
        for element, tags in other.adds.items():
            self.adds.setdefault(element, set()).update(tags)
        self.removes |= other.removes

    def state(self) -> dict:
        return {
            "adds": {k: set(v) for k, v in self.adds.items()},
            "removes": set(self.removes),
        }

    def __eq__(self, other: object) -> bool:
        return isinstance(other, ORSet) and self.state() == other.state()

    def __repr__(self) -> str:
        return f"ORSet(node={self.node_id!r}, value={self.value()})"
