
import pytest

from engine import RelayEngine
from storage import RelayStorage
from cli import handle_command


@pytest.fixture
def storage(tmp_path):
    db = RelayStorage(str(tmp_path / "test.db"))
    db.save(RelayEngine(100))

    yield db

    db.close()


def run(storage, command, *args):
    relay = storage.load()

    events = handle_command(
        storage, relay, command, list(args)
    )

    if events:
        storage.save(relay, events=events)

    return storage.load()


def test_manual_allocation(storage):
    run(storage, "create", "Programming")
    run(storage, "allocate", "Programming", "40")

    relay = run(
        storage, "consume", "Programming", "15"
    )

    assert relay.get_remaining("Programming") == 25
    assert relay.get_status()["consumed"] == 15


def test_reject_overconsumption(storage):
    run(storage, "create", "Programming")
    run(storage, "allocate", "Programming", "40")

    with pytest.raises(ValueError):
        run(storage, "consume", "Programming", "41")

    relay = storage.load()

    assert relay.get_remaining("Programming") == 40
    assert relay.get_status()["consumed"] == 0


def test_rename_and_delete(storage):
    run(storage, "create", "Reserch")
    run(storage, "allocate", "Reserch", "20")

    relay = run(
        storage, "rename", "Reserch", "Research"
    )

    assert "Reserch" not in relay.projects
    assert relay.get_remaining("Research") == 20

    relay = run(storage, "delete", "Research")

    assert "Research" not in relay.projects
    assert relay.get_unallocated() == 100


def test_automatic_allocation(storage, monkeypatch):
    run(storage, "create", "Programming")
    run(storage, "create", "Research")

    answers = iter(["5", "5", "5", "5"])

    monkeypatch.setattr(
        "builtins.input", lambda _: next(answers)
    )

    relay = run(storage, "auto", "10")

    assert relay.get_remaining("Programming") == 45
    assert relay.get_remaining("Research") == 45
    assert relay.get_unallocated() == 10
    assert relay.validate()
