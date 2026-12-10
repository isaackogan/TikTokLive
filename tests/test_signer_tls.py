import ssl

import pytest

from TikTokLive import TikTokLiveClient


@pytest.mark.parametrize("sign_api_key", [None, "api-key"])
def test_sign_server_certificates_are_verified(sign_api_key: str | None) -> None:
    signer_kwargs = {"sign_api_key": sign_api_key} if sign_api_key else {}
    client = TikTokLiveClient(unique_id="@creator", web_kwargs={"signer_kwargs": signer_kwargs})

    context: ssl.SSLContext = client.web.signer.client._transport._pool._ssl_context

    assert context.verify_mode == ssl.CERT_REQUIRED
    assert context.check_hostname
