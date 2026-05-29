import flet as ft
from collections import deque
import asyncio

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from API.Services.favorites import Favorites
    from API.responses import Post

import logging
logger = logging.getLogger("IMGSFEED")

class ImageFeed(ft.GridView):
    def __init__(self, fav_service: Favorites):
        super().__init__()

        self.scroll_ending_subscribers = []
        self._emiting = asyncio.Lock()

        self.fav_service = fav_service

        self.expand = True
        self.spacing = 10
        self.runs_count = 5
        self.padding=ft.Padding(
                left=10,
                right=10,
                top=75,
                bottom=10
        )

        self._buffer = deque()
        self.on_scroll = self.scrolling       
    
    async def scrolling(self, e):
        near_end = (
            e.pixels >= e.max_scroll_extent - 2000 and e.max_scroll_extent != 0
        )

        if near_end and not self._emiting.locked():
            logger.info("Scroll emitted")

            async with self._emiting:
                await asyncio.gather(*[
                    callback()
                    for callback in self.scroll_ending_subscribers
                ])

    async def put_images(self, posts: deque[Post]):       
        self._buffer.extend(posts)
        self.controls.extend(
            [   
                ImageCard(post, self.fav_service)
                for post in posts
            ]
        )

        self.update()

        logger.info(f"Images added {len(posts)}")
    
    async def remove_images(self):       
        await self.scroll_top()

        self.controls = []                      
        self.update() 

        logger.info("Images removed")
        
    async def scroll_top(self):
        await self.scroll_to(
                offset=0,
                duration=300
        )  


class ImageCard(ft.Container):
    placeholder = "Flet\\elements\\placeholder.png" 

    def __init__(self, post: Post, fav_service: Favorites):
        super().__init__()

        self.post = post
        self.update_border()

        self.on_click = self.favorite
        self.fav_service = fav_service

        self.clip_behavior = ft.ClipBehavior.HARD_EDGE

        self._image = ft.Image(
            src=self.post.preview.url if self.post.preview.url else self.placeholder,
            fit=ft.BoxFit.COVER,
            border_radius = 10
        )
        
        self.content = self._image

    def update_border(self):
        if self.post.is_favorited:
            self.border = ft.border.all(3, ft.Colors.YELLOW_ACCENT)
            self.border_radius = 14
            
        else: 
            self.border = None               

    async def favorite(self):
        if self.post.is_favorited:
            await self.fav_service.remove(self.post.id)
        else:
            await self.fav_service.add(self.post.id)

        self.post.is_favorited = not self.post.is_favorited
        self.update_border()