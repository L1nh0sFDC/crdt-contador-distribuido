import pytest
from main import PNCounter

def test_single_node_operations():
    node = PNCounter(node_id="Node_SP")
    node.increment(10)
    node.decrement(3)
    assert node.value() == 7

def test_crdt_merge_convergenced():
    node_a = PNCounter(node_id="Node_SP")
    node_b = PNCounter(node_id="Node_NY")

    node_a.increment(5)
    node_b.increment(10)
    node_b.decrement(2)

    node_a.merge(node_b)
    node_b.merge(node_a)

    assert node_a.value() == node_b.value() == 13

def test_merge_idempotency():
    node_a = PNCounter(node_id="Node_SP")
    node_b = PNCounter(node_id="Node_NY")

    node_a.increment(5)
    node_b.increment(3)

    node_a.merge(node_b)
    initial_val = node_a.value()

    node_a.merge(node_b)
    node_a.merge(node_b)

    assert node_a.value() == initial_val == 8