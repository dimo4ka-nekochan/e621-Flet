import flet as ft
import asyncio

from .floating import create_floating


class FloatingButtons(ft.Container):
    def __init__(self):
        super().__init__()

        create_floating(self, 50, (5, 5))

        self.save_folder_submit_subscribers = []
        self.download_ckicked_subscribers = []

        self.expand_icon = ft.Icon(
            ft.Icons.KEYBOARD_ARROW_LEFT
        )

        self.save_folder_button = ft.IconButton(
            ft.Icons.FOLDER_OPEN,
            on_click=self.pick_save_folder
        )
        self.download_button = ft.IconButton(
            ft.Icons.DOWNLOAD,
            on_click=self.download_ckicked
        )

        self.content = (
            ft.Row(
                controls=[
                    self.expand_icon,
                    self.save_folder_button,
                    self.download_button
                ]
            )
        )
        
        self.animate = ft.Animation(
            300,
            ft.AnimationCurve.EASE_OUT
        )
        self.width = 35
        self.on_hover = self.hover
   
    async def hover(self, e):
        if e.data:
            self.width = 135
        else:
            await asyncio.sleep(0.5)
            self.width = 35

        self.update()    

    async def pick_save_folder(self, e):
        folder_path = await ft.FilePicker().get_directory_path(
            "Папка сохранения"
        )

        if not folder_path:
            return

        await asyncio.gather(*[
            callback(folder_path)     
            for callback  in self.save_folder_submit_subscribers          
        ])               

    async def download_ckicked(self, e):
        await asyncio.gather(*[
            callback()
            for callback  in self.download_ckicked_subscribers
        ])    