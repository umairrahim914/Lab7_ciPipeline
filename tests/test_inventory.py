# tests/test_inventory.py
import pytest
from app.inventory import add_stock, low_stock, remove_stock


@pytest.mark.core
def test_add_stock_creates_and_increments():
    inv = {}
    add_stock(inv, "keyboard", 4)
    add_stock(inv, "keyboard", 6)
    assert inv["keyboard"] == 10


@pytest.mark.core
def test_remove_stock_reduces_quantity():
    inv = {"mouse": 12}
    remove_stock(inv, "mouse", 5)
    assert inv["mouse"] == 7


@pytest.mark.core
def test_low_stock_returns_matching_items():
    inv = {"monitor": 2, "cable": 20, "stand": 5}
    assert low_stock(inv, 5) == ["monitor", "stand"]


def test_remove_stock_raises_when_exceeding_stock():
    inv = {"mouse": 3}
    with pytest.raises(ValueError):
        remove_stock(inv, "mouse", 4)


def test_add_stock_rejects_negative_qty():
    with pytest.raises(ValueError):
        add_stock({}, "keyboard", -2)


def test_low_stock_empty_when_none_below_threshold():
    inv = {"monitor": 10, "cable": 15}
    assert low_stock(inv, 3) == []
