import pytest
from engine import RelayEngine


def make_engine():
    relay = RelayEngine(100)
    relay.create_project("Programming")
    relay.create_project("Research")
    return relay


def test_allocate():
    relay = make_engine()
    relay.allocate("Programming", 40)

    assert relay.get_unallocated() == 60
    assert relay.get_remaining("Programming") == 40
    assert relay.validate()


def test_consume():
    relay = make_engine()
    relay.allocate("Programming", 40)
    relay.consume("Programming", 15)

    assert relay.get_remaining("Programming") == 25
    assert relay.get_status()["consumed"] == 15
    assert relay.validate()


def test_overallocation():
    relay = make_engine()

    with pytest.raises(ValueError):
        relay.allocate("Programming", 101)

    assert relay.get_unallocated() == 100


def test_overconsumption():
    relay = make_engine()
    relay.allocate("Programming", 20)

    with pytest.raises(ValueError):
        relay.consume("Programming", 21)

    assert relay.get_remaining("Programming") == 20


def test_transfer():
    relay = make_engine()
    relay.allocate("Programming", 40)
    relay.allocate("Research", 30)

    relay.transfer("Research", "Programming", 10)

    assert relay.get_remaining("Programming") == 50
    assert relay.get_remaining("Research") == 20
    assert relay.get_unallocated() == 30
    assert relay.validate()


def test_release():
    relay = make_engine()
    relay.allocate("Programming", 40)
    relay.release("Programming", 10)

    assert relay.get_remaining("Programming") == 30
    assert relay.get_unallocated() == 70
    assert relay.validate()


def test_negative_amount():
    relay = make_engine()

    with pytest.raises(ValueError):
        relay.allocate("Programming", -10)
