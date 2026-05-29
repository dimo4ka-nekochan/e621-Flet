from ..endpoints import Endpoints
from ..Network.connection import https_client
from collections import deque
from ..cache import cache

from ..responses import Tag


class Tags:
    path = Endpoints.tags

    def __init__(self):
        self._limit: int
    
    def limit(self, number: int):
        self._limit = number
        return self

    def __call__(self, name: str|None = None) -> deque[Tag]:
        json_tags =  https_client.get_json(self.path(name))
        return deque([
            Tag(**json_tag)
            for json_tag in json_tags
        ])
    
    def __iter__(self):
        buffer = self()
        returned = 0

        while True:
            if len(buffer) == 0:
                return

            last_tag = buffer[-1]

            while len(buffer) > 0:
                returned += 1
                yield buffer.popleft()

                if returned == self._limit:
                    return

            cached_buffer: deque[Tag] = cache.get(f"tags:{last_tag.id}:{self._limit}")
            if cached_buffer:
                buffer = cached_buffer

            else:
                buffer = deque([
                    Tag(**json_tag)
                    for json_tag in https_client.get_json(
                        self.path(),
                        params={
                            "page": f"b{last_tag.id}"
                        }
                    )
                ])

                cache.set(
                    f"tags:{last_tag.id}:{self._limit}",
                    buffer,
                    expire=604800
                )