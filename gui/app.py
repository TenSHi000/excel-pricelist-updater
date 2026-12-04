from customtkinter import CTk
from gui.components.update_list_frame import UpdateListFrm
from gui.components.lists_to_actualizate import ListToActualizate
from core.update_lists import Update


class App(CTk):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.__obj = Update()

        self.title("Actualización de Listas")
        self.grid_rowconfigure((0, 1), weight=1)
        self.grid_columnconfigure(0, weight=1)
        self.geometry("520x520")
        self.minsize(500, 480)
        self.maxsize(800, 800)

        self.updatedListFrm = UpdateListFrm(self)
        self.updatedListFrm.grid(row=0, column=0, pady=20, padx=20, sticky="ew")

        self.listToUpdateFrm = ListToActualizate(self)
        self.listToUpdateFrm.grid(row=1, column=0, pady=(0, 20), padx=20, sticky="new")

    def getObj(self):
        return self.__obj
