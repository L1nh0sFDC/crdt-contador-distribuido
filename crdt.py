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
class PNCounter:
    """Distributed counter supporting concurrent increments and decrements."""

    def __init__(self, node_id: str):
        self.node_id = node_id
        self.p: dict[str, int] = {}
        self.n: dict[str, int] = {}

    def increment(self, amount: int = 1) -> None:
        if amount <= 0:
            raise ValueError("increment() requires amount > 0")
            )
        self.p[self.node_id] = self.p.get(self.node_id, 0) + amount

    def decrement(self, amount: int = 1) -> None:
        if amount <= 0:
           raise ValueError("decrement() requires amount > 0")
        self.n[self.node_id] = self.n.get(self.node_id, 0) + amount

    def value(self) -> int:
        return sum(self.p.values()) - sum(self.n.values())

    def merge(self, other: "PNCounter") -> None:
        """Merge another counter state using the CRDT max rule."""
        for node, count in other.p.items():
            self.p[node] = max(self.p.get(node, 0), count)
        for node, count in other.n.items():
            self.n[node] = max(self.n.get(node, 0), count)

    def state(self) -> dict:
        """Return the complete internal state."""
        return {"p": dict(self.p), "n": dict(self.n)}

    def __eq__(self, other: object) -> bool:
        return isinstance(other, PNCounter) and self.state() == other.state()

    def __repr__(self) -> str:
        return f"PNCounter(node={self.node_id!r}, value={self.value()})"


class ORSet:
    class ORSet:
    """Observed-Remove Set supporting concurrent additions and removals."""

    def __init__(self, node_id: str):
        self.node_id = node_id
        self.adds: dict[Hashable, set[str]] = {}
        self.removes: set[str] = set()

    def add(self, element: Hashable) -> None:
        tag = f"{self.node_id}:{uuid.uuid4()}"
        self.adds.setdefault(element, set()).add(tag)

    def remove(self, element: Hashable) -> None:
        """Remove all observed tags for an element."""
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
