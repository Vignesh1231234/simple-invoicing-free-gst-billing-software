"""Tests for due-date validation on invoice creation (#1250)."""

import pytest

from tests.api.test_invoice_view_filters_export import (
    _create_invoice,
    _create_ledger,
    _create_product,
)


def _invoice(client, product_id, ledger_id, **extra):
    res = client.post("/api/invoices/", json={
        "ledger_id": ledger_id,
        "voucher_type": "sales",
        "invoice_date": "2026-12-01",
        "tax_inclusive": False,
        "apply_round_off": False,
        "items": [{"product_id": product_id, "quantity": 2, "unit_price": 100}],
        **extra,
    })
    return res


def test_due_date_before_invoice_date_is_rejected(client):
    product = _create_product(client, "DD-1", "Due Date Product")
    ledger = _create_ledger(client, "Due Date Customer", "27AADCB2230M1ZT")

    res = _invoice(client, product["id"], ledger["id"], due_date="2026-11-01")

    assert res.status_code == 422, res.text
    assert "Due date can't be before the invoice date" in res.text


def test_due_date_equal_to_invoice_date_is_accepted(client):
    product = _create_product(client, "DD-2", "Due Date Product")
    ledger = _create_ledger(client, "Due Date Customer", "27AADCB2230M1ZT")

    res = _invoice(client, product["id"], ledger["id"], due_date="2026-12-01")

    assert res.status_code == 200, res.text


def test_due_date_after_invoice_date_is_accepted(client):
    product = _create_product(client, "DD-3", "Due Date Product")
    ledger = _create_ledger(client, "Due Date Customer", "27AADCB2230M1ZT")

    res = _invoice(client, product["id"], ledger["id"], due_date="2026-12-15")

    assert res.status_code == 200, res.text