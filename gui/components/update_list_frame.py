from tkinter import messagebox

from customtkinter import CTkFrame
import gui.styles.factories as sf
from gui.styles.colors import COLOR_BG_FRAMES


class UpdateListFrm(CTkFrame):
    def __init__(self, master, **kwargs):
        kwargs.setdefault("fg_color", COLOR_BG_FRAMES)
        kwargs.setdefault("border_width", 0)
        super().__init__(master, **kwargs)

        self.grid_columnconfigure(0, weight=1)

        self.title = sf.title(self, "Paso 1: Inventario actualizado")
        self.title.grid(row=0, column=0, columnspan=2, sticky="ew")

        self.instruccion = sf.instruction(self, "Seleccione el archivo de inventario:")
        self.instruccion.grid(row=1, column=0, padx=20, sticky="w")

        self.filesContainer = sf.filesContainer(self, "Ningún inventario seleccionado")
        self.filesContainer.grid(row=2, column=0, padx=(20, 5), pady=10, sticky="ew")

        self.btn = sf.searchFileBtn(self, "Seleccionar inventario", self._getNewUpdateList)
        self.btn.grid(row=2, column=1, padx=(0, 20), pady=10, sticky="w")

    def _getNewUpdateList(self):
        obj = self.master.getObj()
        file = obj.getUpdatedList()
        if not file:
            return  # el usuario canceló

        top = self.winfo_toplevel()
        try:
            # Solo guarda el archivo en `obj` si es válido
            obj.getProductsFromRef(file)
        except ValueError as e:
            messagebox.showerror("Archivo no compatible", str(e), parent=top)
            return
        except Exception:
            messagebox.showerror("Archivo no compatible",
                                 "No se pudo leer el archivo seleccionado.", parent=top)
            return

        self.filesContainer.configure(state="normal")
        self.filesContainer.delete(0, "end")
        self.filesContainer.insert(0, file)
        self.filesContainer.configure(state="disabled")
