import asyncio
from enum import StrEnum

from ..endpoints import Endpoints
from ..Network.connection import https_client
from ..cache import cache

import logging
logger = logging.getLogger("FAV")


class FavPost:
    class Act(StrEnum):
        ADD = "add"
        REMOVE = "remove"

    def __init__(self, action: Act, id: int):
        self.action = action
        self.id = id
        self.is_duplicated = False

        self.last_action = self.get_last_action()
        self.remember()

        self.is_duplicated = (
            self.last_action is not None
            and self.last_action == self.action
        )        

    def get_last_action(self):
        return cache.get(f"FAV:{self.id}")

    def remember(self):
        cache.set(f"FAV:{self.id}", self.action, expire=3600)

    def forget(self):
        cache.delete(f"FAV:{self.id}")


class Favorites:
    path = Endpoints.favorites

    def __init__(self):
        self.queue = asyncio.Queue()
        self.is_service_run = False

    async def add(self, id: int):
        if not self.is_service_run:
            self.start_service()

        fav_post = FavPost(FavPost.Act.ADD, id)
        if fav_post.is_duplicated:
            return
        
        await self.queue.put(fav_post)

    async def remove(self, id: int):
        if not self.is_service_run:
            self.start_service()

        fav_post = FavPost(FavPost.Act.REMOVE, id)
        if fav_post.is_duplicated:
            return
        
        await self.queue.put(fav_post)       

    def start_service(self):
        self.is_service_run = True
        asyncio.create_task(self._service())       

    async def _service(self):
        logger.info("Favorites service started")

        while True:
            fav_post: FavPost = await self.queue.get()

            try:
                if fav_post.action == FavPost.Act.REMOVE:
                    await https_client.delete(Favorites.path(str(fav_post.id)))
                else:
                    await https_client.post(
                        Favorites.path(),
                        data={"post_id": fav_post.id}
                    )
                
                logger.info(f"{fav_post.id}: {fav_post.action}")

            except Exception:
                logger.exception("Favorites service error")
                fav_post.forget()
            finally:
                self.queue.task_done()