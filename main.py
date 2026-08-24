class PNCounter:
    """PN-Counter (Positive-Negative Counter): Estrutura CRDT para

    incrementos e decrementos concorrentes sem conflitos.
    """

    def __init__(self, node_id: str):
        self.node_id = node_id
        self.p = {}
        self.n = {}

    def increment(self, amount=1):
        self.p[self.node_id] = self.p.get(self.node_id, 0) + amount

    def decrement(self, amount=1):
        self.n[self.node_id] = self.n.get(self.node_id, 0) + amount

    def value(self) -> int:
        return sum(self.p.values()) - sum(self.n.values())

    def merge(self, other: "PNCounter"):
        """Funde os estados pegando sempre a maior contagem por nó (Idempotente e Comutativa)."""
        for node, count in other.p.items():
            self.p[node] = max(self.p.get(node, 0), count)
        for node, count in other.n.items():
            self.n[node] = max(self.n.get(node, 0), count)


if __name__ == "__main__":
    node_a = PNCounter("Node_SP")
    node_b = PNCounter("Node_NY")

    node_a.increment(5)
    node_b.increment(10)
    node_b.decrement(2)

    node_a.merge(node_b)
    node_b.merge(node_a)

    print(f"Valor Sincronizado SP: {node_a.value()}")
    print(f"Valor Sincronizado NY: {node_b.value()}")