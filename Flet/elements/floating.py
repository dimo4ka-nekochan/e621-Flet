import flet as ft


def create_floating(
    control: ft.Control,
    border_radius: int = 12,
    padding: tuple[int, int] = (20, 10),
):
    control.blur = 8

    control.bgcolor = "#CC11161C"

    control.border_radius = border_radius

    control.border = ft.border.all(
        0.6,
        "#22FFFFFF"
    )

    control.shadow = ft.BoxShadow(
        blur_radius=18,
        spread_radius=0,
        color="#60000000",
        offset=ft.Offset(0, 4),
    )

    control.padding = ft.padding.symmetric(
        horizontal=padding[0],
        vertical=padding[1]
    )

    return control
