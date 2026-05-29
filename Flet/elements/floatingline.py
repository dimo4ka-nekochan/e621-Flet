import flet as ft
import asyncio
from random import uniform

from .floating import create_floating


class FloatingLine(ft.Container):
    def __init__(self, search_vale = "", login_value = "", api_value = ""):
        super().__init__()
        
        create_floating(self)
        
        self.search_line_submit_subscribers = []
        self.login_line_submit_subscribers = []
        self.api_key_line_submit_subscribers = []
        
        self.title = ft.Row(
            spacing=10,
            controls=[
                ft.Container(
                    content=ft.Icon(
                        ft.Icons.PETS,
                        size=28,
                        color="#6AA9FF"
                    ),

                    on_click=self.shake,
                    animate_offset=ft.Animation(50)
                ),

                ft.Text(
                    spans=[
                        ft.TextSpan(
                            "E",
                            ft.TextStyle(
                                color="#E6E6E6",
                                weight=ft.FontWeight.W_700,
                            )
                        ),

                        ft.TextSpan(
                            "621",
                            ft.TextStyle(
                                color="#6AA9FF",
                                weight=ft.FontWeight.W_800,
                            )
                        ),

                        ft.TextSpan(
                            " Flet",
                            ft.TextStyle(
                                color="#E6E6E6",
                                weight=ft.FontWeight.W_700,
                            )
                        ),
                    ],
                    size=24
                )
            ]
        )
        self.search_line = ft.TextField(
            label="Search",
            width=400,
            on_blur=self.text_changed,
            value=search_vale,
            suffix_icon=ft.Icons.SEARCH,
            data=self.search_line_submit_subscribers
        )
        self.login_line = ft.TextField(
            label="Login",
            width=200,
            on_blur=self.text_changed,
            value=login_value,
            suffix_icon=ft.Icons.PERSON,
            data=self.login_line_submit_subscribers
        )
        self.api_key_line = ft.TextField(
            label="API Key",
            password=True,
            can_reveal_password=True,
            width=200,
            on_blur=self.text_changed,
            value=api_value,
            suffix_icon=ft.Icons.KEY,
            data=self.api_key_line_submit_subscribers
        )

        self.content = (
            ft.Row(
                controls=[
                    self.title,
                    ft.TransparentPointer(expand=True),
                    self.search_line,
                    self.login_line,
                    self.api_key_line
                ]
            )
        )

    async def shake(self, e):
        control = e.control

        for _ in range(5):
            control.offset = ft.Offset(
                uniform(-0.10, 0.10),
                uniform(-0.10, 0.10)          
            )

            control.update()

            await asyncio.sleep(0.03)

        control.offset = ft.Offset(0, 0)
        control.update()

    async def text_changed(self, e):
        await asyncio.gather(*[
            callback(e.control.value) 
            for callback in e.control.data
        ])