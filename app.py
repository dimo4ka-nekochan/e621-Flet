import flet as ft

from Flet.elements.floatingline import FloatingLine
from Flet.elements.imagearrow import ImageFeed
from Flet.elements.floatingbuttons import FloatingButtons

from API.client import Client as E621API
from API.cache import cache

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from API.Services.posts import PostIterator

import logging
logging.getLogger("flet").disabled = True
logging.getLogger("flet_desktop").disabled = True
logger = logging.getLogger("APP")


def cache_get(key):
    cached = cache.get(f"settings:{key}")
    if cached:
        return str(cached)
    
    return ""

def cache_set(key, value):
    cache.set(f"settings:{key}", value)


class AppState:
    def __init__(self):
        self.login = cache_get("login")
        self.api_key = cache_get("api")
        self.search = cache_get("search")
        self.searched_posts: PostIterator|None = None


class App(ft.Stack):
    def __init__(self):
        super().__init__()

        self.client = E621API()
        self.state = AppState()    

        self.expand = True
    
        self.floating_line = FloatingLine(
            self.state.search,
            self.state.login,
            self.state.api_key
        )
        self.image_feed = ImageFeed(self.client.favorites)        
        self.floating_buttons = FloatingButtons()

        self.subscribe_events()

        self.controls = [
            self.image_feed,

            ft.Container(
                top=0,
                left=0,
                right=0,
                content=self.floating_line
            ),

            ft.Container(
                right=20,
                bottom=20,
                content=self.floating_buttons
            )
        ]
    
    def subscribe_events(self):
        async def change_auth_lines(value):
            if (self.state.login, self.state.api_key) == (self.floating_line.login_line.value, self.floating_line.api_key_line.value):
                return
            
            self.state.login = self.floating_line.login_line.value
            self.state.api_key = self.floating_line.api_key_line.value   

            await self.relogin()        

        self.floating_line.login_line_submit_subscribers.append(change_auth_lines)
        self.floating_line.api_key_line_submit_subscribers.append(change_auth_lines)

        async def change_search_line(value):
            if value == self.state.search:
                return
            
            self.state.search = value
            await self.clear_image_feed()

        self.floating_line.search_line_submit_subscribers.append(change_search_line)

        self.image_feed.scroll_ending_subscribers.append(self.add_pictures_to_feed)

    async def relogin(self):
        self.client.auth(self.state.login, self.state.api_key)
        await self.clear_image_feed()

    async def add_pictures_to_feed(self):
        try:
            if not self.state.searched_posts:
                self.state.searched_posts = self.client.posts(self.state.search)

            await self.image_feed.put_images(await self.state.searched_posts.take())           
        except Exception as e:
            logger.exception("Unhandled exception")
            self.show_message(f"{type(e).__name__}: {e}", ft.Colors.RED)

    async def clear_image_feed(self):
        self.state.searched_posts = None
        await self.image_feed.remove_images()
        await self.add_pictures_to_feed()    

    async def on_close(self, e):
        cache_set("login", self.state.login)
        cache_set("api", self.state.api_key)
        cache_set("search", self.state.search)

    def show_message(self, msg: str, msg_color: ft.Colors = ft.Colors.GREEN):
        self.page.overlay.append(ft.SnackBar(
            content=ft.Text(msg),
            bgcolor=msg_color,
            duration=10000,
            open=True
        ))

        self.page.update()

    @classmethod
    async def run(cls, page: ft.Page):
        self = cls()
        
        page.add(self)
        page.on_close = self.on_close

        await self.relogin()
    
        return self


if __name__ == "__main__":
    ft.run(App.run) 