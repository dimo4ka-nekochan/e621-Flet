from ..endpoints import Endpoints
from ..Network.connection import https_client
from ..cache import cache
from ..params import Query
from ..responses import Post

from collections import deque

import logging
logger = logging.getLogger("POSTS")
    

class Posts:
    path = Endpoints.posts

    def __init__(self, query: Query):
        self.query = query

    def __call__(self, q: set[str]= set()):  
        query = self.query.copy()
        query.tags.add(*q)

        return PostIterator(query)
    
    def __iter__(self):
        return PostIterator(self.query.copy())


class PostIterator:
    def __init__(self, query: Query):
        logger.info("Search query has created")

        self.query = query
        self._limit: int| None = None
        self._iterator = self._iter_posts()

    def limit(self, number: int):
        self._limit = number
        return self

    async def take(self, limit: int = 100):
        returned = deque()

        async for post in self:
            returned.append(post)

            if len(returned) >= limit:
                break
 
        return returned

    async def _search(self):
        json_response = await https_client.get_json(Posts.path(),params=self.query.build())
        json_posts = json_response.get("posts", [])

        return deque([
            Post(**json_post)
            for json_post in json_posts
        ])

    def __aiter__(self):
        return self._iterator

    async def _iter_posts(self):
        buffer = await self._search()
        returned = 0

        while True:
            if len(buffer) == 0:
                logger.info("Search query is over")
                self.query.page = ""
                return

            last_post: Post = buffer[-1]

            while len(buffer) > 0:
                returned += 1
                yield buffer.popleft()

                if self._limit and returned == self._limit:
                    logger.info("Search query has reached its limit")
                    self.query.page = ""
                    return

            cached_buffer = cache.get(f"posts:{last_post.id}:{self.query.tags.build()}")
            if cached_buffer:
                logger.info(f"{len(cached_buffer)} posts loaded from the cache")
                buffer: deque = deque(cached_buffer)

            else:
                self.query.page = f"b{last_post.id}"
                buffer = await self._search()
                logger.info(f"{len(buffer)} posts loaded")

                cache.set(
                    f"posts:{last_post.id}:{self.query.tags.build()}",
                    list(buffer),
                    expire=900
                )