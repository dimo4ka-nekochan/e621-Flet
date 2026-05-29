import flet as ft
from collections import deque
import asyncio

from API.responses import Post

import logging
logger = logging.getLogger("IMGSFEED")

class ImageFeed(ft.GridView):
    def __init__(self):
        super().__init__()

        self.scroll_ending_subscribers = []
        self._emiting = asyncio.Lock()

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
            e.pixels >= e.max_scroll_extent - 2000
        )

        if near_end and not self._emiting.locked():
            logger.info("Scroll end emitted")

            async with self._emiting:
                await asyncio.gather(*[
                    callback()
                    for callback in self.scroll_ending_subscribers
                ])

    async def put_images(self, posts: deque[Post]):       
        self._buffer.extend(posts)
        self.controls.extend(
            [   
                ImageCard(post)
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

    def __init__(self, post: Post):
        super().__init__()

        self.post = post

        self._image = ft.Image(
            src=self.post.preview.url if self.post.preview.url else self.placeholder,
            fit=ft.BoxFit.COVER,
            border_radius=10
        )
        
        self.content = self._image