import httpx
from collections.abc import Callable
from httpx._client import UseClientDefault
from httpx._types import RequestExtensions
import truststore
truststore.inject_into_ssl()

from ..Services.login import logining


import logging
logger = logging.getLogger("NET")


class AsyncHTTPSClient(httpx.AsyncClient):
    _headers = {
        "User-Agent": "E621-Flet-App/1.0 (by ia_nekochan)"
    }

    _limits=httpx.Limits(
        max_connections=3,
        max_keepalive_connections=5
    )   

    def __init__(self):
        super().__init__(
            limits=self._limits,
            headers=self._headers)

        self.headers = self._headers
        self.limits = self._limits
        
        self.request_event_subscribers: list[Callable[[], None]] = []
        self.downloaded_event_subscribers: list[Callable[[], None]] = []
     
    def change_auth(self, login: str, api_key: str): 
        self.auth = (login, api_key)

    async def get_json(self, url: str, params: dict|None = None) -> dict:
        response = await self.get(url, params=params)
        response.raise_for_status()

        for subscriber in self.request_event_subscribers:
            subscriber()

        return response.json()

    async def download(self, url) -> bytes:
        response = await self.get(url)
        response.raise_for_status()

        async for subscriber in self.downloaded_event_subscribers:
            subscriber()

        return response.content
    
    async def post(self, url, data, params=None):
        response = await super().post(url=url, params=params, data=data)
        response.raise_for_status()

        return response

    async def delete(self, url, params=None):
        response = await super().delete(url=url, params=params)
        response.raise_for_status()

        return response

https_client = AsyncHTTPSClient()
logining.change_auth_credentials_subscribers.append(https_client.change_auth)    