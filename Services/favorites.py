from collections import deque

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from ..API.client import Client as E621API
    from ..API.Services.posts import PostIterator
    from ..API.responses import Post


class Seach:
    def __init__(self)
class SearchManager:
    def __init__(self, client: E621API):
        self.client = client
        self._iterator: PostIterator

    def __call__(self, q: str = ""):
        self._iterator = self.client.posts(q)

    def next_batch(self, limit: int = 100) -> deque[Post]:
        if not self._iterator:
            self()

        posts = deque()
        
        for post in self._iterator:
            posts.append(post)
                
            if len(posts) >= limit:
                break

        return posts


