"""Test the connection."""
import logging
from unittest.mock import AsyncMock, Mock

import pytest
from pytest_httpx import HTTPXMock

from netdata import Netdata
import httpx


@pytest.mark.asyncio
async def test_timeout(httpx_mock: HTTPXMock):
    """Test if the connection is hitting the timeout."""

    def raise_timeout(request):
        """Set the timeout for the requests."""
        raise httpx.ReadTimeout(
            f"Unable to read within {request.extensions['timeout']}", request=request
        )

    httpx_mock.add_callback(raise_timeout)

    with pytest.raises(httpx.ReadTimeout):
        client = Netdata("localhost")
        await client.get_info()


@pytest.mark.asyncio
@pytest.mark.parametrize("level", [logging.INFO, logging.DEBUG])
async def test_get_data_decodes_once(level, caplog):
    """Decode a successful response once regardless of the log level."""
    response = httpx.Response(200, json={"value": 42})
    response.json = Mock(wraps=response.json)
    client = AsyncMock(spec=httpx.AsyncClient)
    client.get.return_value = response
    netdata = Netdata("localhost", httpx_client=client)

    with caplog.at_level(level, logger="netdata"):
        data = await netdata.get_data(netdata.base_url)

    assert data == {"value": 42}
    response.json.assert_called_once_with()
