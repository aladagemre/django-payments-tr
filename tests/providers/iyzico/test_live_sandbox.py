"""Live smoke test against the real iyzico sandbox.

Skipped by default (and in CI). To run it::

    IYZICO_LIVE_TESTS=1 IYZICO_API_KEY=... IYZICO_SECRET_KEY=... \
        uv run pytest tests/providers/iyzico/test_live_sandbox.py -m live

It creates a checkout form and retrieves it unpaid; no money moves. The keys
are read from the environment only and are never logged.
"""

import os
from types import SimpleNamespace

import pytest

pytestmark = [
    pytest.mark.live,
    pytest.mark.skipif(
        not (
            os.environ.get("IYZICO_LIVE_TESTS") == "1"
            and os.environ.get("IYZICO_API_KEY")
            and os.environ.get("IYZICO_SECRET_KEY")
        ),
        reason="live sandbox test: set IYZICO_LIVE_TESTS=1, IYZICO_API_KEY and IYZICO_SECRET_KEY",
    ),
]


def test_checkout_form_create_and_retrieve_roundtrip(settings):
    from payments_tr.providers.base import BuyerInfo
    from payments_tr.providers.iyzico.provider import IyzicoProvider

    settings.IYZICO_API_KEY = os.environ["IYZICO_API_KEY"]
    settings.IYZICO_SECRET_KEY = os.environ["IYZICO_SECRET_KEY"]
    settings.IYZICO_BASE_URL = "https://sandbox-api.iyzipay.com"

    provider = IyzicoProvider()
    created = provider.create_payment(
        SimpleNamespace(id="live-smoke-1", amount=10000),
        callback_url="https://example.com/callback/",
        buyer_info=BuyerInfo(
            id="BY-live-1",
            email="ayse.yilmaz@example.com",
            name="Ayşe",
            surname="Yılmaz",
            phone="+905551234567",
            identity_number="11111111111",
            ip="85.105.1.2",
        ),
    )

    assert created.success is True, created.error_message
    assert created.token
    assert created.checkout_url and "iyzipay.com" in created.checkout_url

    # Unpaid token: iyzico answers with its own failure, not a client-side crash.
    confirmed = provider.confirm_payment(created.token)
    assert confirmed.success is False
    assert confirmed.error_message
    assert "TypeError" not in confirmed.error_message
