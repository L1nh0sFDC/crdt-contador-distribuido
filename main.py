"""
main.py — Demonstração interativa dos CRDTs implementados em crdt.py

A lógica de negócio (PNCounter, ORSet) vive em crdt.py, separada
deste script. Isso permite que test_crdt.py importe as classes
diretamente, sem depender do fluxo de print() daqui.
"""

from crdt import PNCounter, ORSet


def demo_pn_counter() -> None:
    print("=" * 60)
    print("PNCounter — contador distribuído")
    print("=" * 60)

    node_sp = PNCounter("Node_SP")
    node_ny = PNCounter("Node_NY")

    node_sp.increment(5)
    node_ny.increment(10)
    node_ny.decrement(2)

    print(f"Antes do merge -> SP: {node_sp.value()} | NY: {node_ny.value()}")

    node_sp.merge(node_ny)
    node_ny.merge(node_sp)

    print(f"Depois do merge -> SP: {node_sp.value()} | NY: {node_ny.value()}")
    print(f"Convergiram para o mesmo ESTADO interno: {node_sp == node_ny}")


def demo_or_set() -> None:
    print()
    print("=" * 60)
    print("ORSet — conjunto distribuído com add/remove concorrentes")
    print("=" * 60)

    set_sp = ORSet("Node_SP")
    set_ny = ORSet("Node_NY")

    set_sp.add("maca")
    set_sp.merge(set_ny)
    set_ny.merge(set_sp)  # sincroniza estado inicial entre os dois nós

    # Cenário de concorrência: SP remove "maca" (só vê a tag que criou).
    # Ao mesmo tempo, NY -- sem saber da remoção -- readiciona "maca",
    # gerando uma tag nova.
    set_sp.remove("maca")
    set_ny.add("maca")

    print(f"Antes do merge -> SP: {set_sp.value()} | NY: {set_ny.value()}")

    set_sp.merge(set_ny)
    set_ny.merge(set_sp)

    print(f"Depois do merge -> SP: {set_sp.value()} | NY: {set_ny.value()}")
    print("'maca' sobrevive: a tag nova do NY nunca foi observada como removida (add-wins).")
    print(f"Convergiram para o mesmo ESTADO interno: {set_sp == set_ny}")


if __name__ == "__main__":
    demo_pn_counter()
    demo_or_set()
