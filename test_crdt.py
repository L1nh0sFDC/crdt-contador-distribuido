"""
test_crdt.py — Suíte de testes das propriedades matemáticas dos CRDTs

Não testamos só "o número final bate". Testamos as três propriedades
que DEFINEM um CvRDT — comutatividade, associatividade e idempotência
— e cenários de concorrência real (partição de rede, add/remove
concorrentes) que são o motivo de o CRDT existir.
"""

import pytest
from crdt import PNCounter, ORSet


# ---------------------------------------------------------------------------
# PNCounter
# ---------------------------------------------------------------------------

class TestPNCounterLocal:
    def test_incrementa_e_decrementa_localmente(self):
        node = PNCounter("Node_SP")
        node.increment(10)
        node.decrement(3)
        assert node.value() == 7

    def test_increment_rejeita_valor_nao_positivo(self):
        node = PNCounter("Node_SP")
        with pytest.raises(ValueError):
            node.increment(0)
        with pytest.raises(ValueError):
            node.increment(-5)

    def test_decrement_rejeita_valor_nao_positivo(self):
        node = PNCounter("Node_SP")
        with pytest.raises(ValueError):
            node.decrement(-1)


class TestPNCounterMerge:
    def test_merge_e_comutativo(self):
        """A.merge(B) e B.merge(A) devem chegar ao mesmo valor —
        a ordem de recebimento de updates entre réplicas não importa."""
        a1, b1 = PNCounter("A"), PNCounter("B")
        a1.increment(5)
        b1.increment(10)
        b1.decrement(2)
        a1.merge(b1)

        a2, b2 = PNCounter("A"), PNCounter("B")
        a2.increment(5)
        b2.increment(10)
        b2.decrement(2)
        b2.merge(a2)

        assert a1.value() == b2.value() == 13

    def test_merge_e_associativo_com_tres_nos(self):
        """(A.merge(B)).merge(C) == A.merge(B.merge(C)) —
        o agrupamento das fusões não pode alterar o resultado."""
        def make_nodes():
            a, b, c = PNCounter("A"), PNCounter("B"), PNCounter("C")
            a.increment(5)
            b.increment(3)
            b.decrement(1)
            c.increment(7)
            return a, b, c

        a1, b1, c1 = make_nodes()
        a1.merge(b1)
        a1.merge(c1)

        a2, b2, c2 = make_nodes()
        b2.merge(c2)
        a2.merge(b2)

        assert a1.value() == a2.value() == 14

    def test_merge_e_idempotente(self):
        """Receber o mesmo pacote de sincronização várias vezes (rede
        duplicando mensagens) não pode alterar o resultado."""
        a, b = PNCounter("A"), PNCounter("B")
        a.increment(5)
        b.increment(3)
        a.merge(b)
        valor_apos_primeiro_merge = a.value()

        a.merge(b)
        a.merge(b)
        a.merge(b)

        assert a.value() == valor_apos_primeiro_merge == 8

    def test_convergencia_apos_particao_e_reconexao_em_ordem_arbitraria(self):
        """Simula 3 nós operando OFFLINE (partição de rede) e depois
        reconectando via gossip em ordem não-determinística. Todos
        devem convergir para o mesmo ESTADO, não só o mesmo número."""
        a, b, c = PNCounter("A"), PNCounter("B"), PNCounter("C")
        a.increment(5)
        b.increment(3)
        c.decrement(2)

        a.merge(b)
        a.merge(c)
        b.merge(c)
        b.merge(a)
        c.merge(a)
        c.merge(b)

        assert a.value() == b.value() == c.value() == 6
        assert a == b == c  # compara state(), não só value()


# ---------------------------------------------------------------------------
# ORSet
# ---------------------------------------------------------------------------

class TestORSetLocal:
    def test_add_e_contains(self):
        s = ORSet("Node_SP")
        s.add("maca")
        assert s.contains("maca")
        assert "maca" in s.value()

    def test_remove_apos_add(self):
        s = ORSet("Node_SP")
        s.add("maca")
        s.remove("maca")
        assert not s.contains("maca")

    def test_readicao_apos_remocao_local(self):
        s = ORSet("Node_SP")
        s.add("maca")
        s.remove("maca")
        s.add("maca")  # gera tag nova, distinta da que foi removida
        assert s.contains("maca")


class TestORSetMerge:
    def test_add_concorrente_com_remove_e_add_wins(self):
        """Cenário central do OR-Set: A remove 'maca' vendo só a tag que
        criou. Concorrentemente, sem saber da remoção, B adiciona 'maca'
        de novo (tag nova). Ao sincronizar, o elemento sobrevive — a
        tag do B nunca foi observada como removida por ninguém. Essa é
        a semântica 'add-wins' que diferencia o OR-Set do 2P-Set (onde
        a remoção seria permanente)."""
        a, b = ORSet("A"), ORSet("B")
        a.add("maca")
        a.merge(b)
        b.merge(a)  # sincroniza estado inicial

        a.remove("maca")
        b.add("maca")  # concorrente à remoção de A

        a.merge(b)
        b.merge(a)

        assert a.contains("maca")
        assert b.contains("maca")
        assert a == b

    def test_merge_e_idempotente(self):
        a, b = ORSet("A"), ORSet("B")
        a.add("x")
        b.add("y")
        a.merge(b)
        estado_apos_primeiro_merge = a.state()

        a.merge(b)
        a.merge(b)

        assert a.state() == estado_apos_primeiro_merge

    def test_merge_e_comutativo(self):
        a1, b1 = ORSet("A"), ORSet("B")
        a1.add("x")
        b1.add("y")
        a1.merge(b1)

        a2, b2 = ORSet("A"), ORSet("B")
        a2.add("x")
        b2.add("y")
        b2.merge(a2)

        assert a1.value() == b2.value() == {"x", "y"}
