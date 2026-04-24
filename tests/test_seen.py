from pathlib import Path

from airesearch.seen import SeenStore


def test_seen_store_roundtrip(tmp_path: Path):
    p = tmp_path / "seen.json"
    store = SeenStore(p)
    assert not store.contains("u1")
    store.add("u1")
    store.add("u2")
    store.save()

    store2 = SeenStore(p)
    assert store2.contains("u1")
    assert store2.contains("u2")
    assert not store2.contains("u3")
