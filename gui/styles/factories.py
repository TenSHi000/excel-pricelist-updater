from customtkinter import (
    CTkLabel,
    CTkEntry,
    CTkButton,
    CTkImage
)
import gui.styles.colors as t
from PIL import Image


def title(master, txt) -> CTkLabel:
    return CTkLabel(
        master=master,
        height=25,
        text=txt,
        text_color=t.COLOR_TITLE,
        fg_color=t.COLOR_BG_TITLE,
        font=("Arial", 16, "bold"),
    )


def instruction(master, txt) -> CTkLabel:
    return CTkLabel(
        master=master,
        text=txt,
        text_color=t.COLOR_TEXT,
        font=("Arial", 14, "bold")
    )


def filesContainer(master, txt) -> CTkEntry:
    entry = CTkEntry(
        master=master,
        width=300,  # antes 600: no cabía en la ventana; ahora se estira con sticky="ew"
        height=35,
    )
    entry.insert(0, txt)
    entry.configure(state="disabled")
    return entry


def searchFileBtn(master, txt, click) -> CTkButton:
    return CTkButton(
        master=master,
        width=30,
        height=20,
        border_spacing=3,
        text=txt,
        text_color=t.COLOR_TEXT_BUTTON,
        fg_color=t.COLOR_BG_BUTTON,
        command=click
    )


def textFiles(master, txt) -> CTkLabel:
    return CTkLabel(
        master=master,
        height=16,
        text=txt
    )


def buttonDelate(master, click) -> CTkButton:
    img = Image.open("gui/assets/trash-icon.png")
    icon = CTkImage(img, size=(20, 25))

    return CTkButton(
        master=master,
        image=icon,
        text=None,
        fg_color="transparent",
        hover_color="#e7e7e7",
        command=click
    )
