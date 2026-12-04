import queue
import threading
from os.path import basename
from tkinter import messagebox

from customtkinter import CTkFrame, CTkButton, CTkProgressBar, CTkLabel
import gui.styles.factories as sf
from gui.styles.colors import (
    COLOR_BG_FRAMES,
    COLOR_BG_BUTTON_U,
    COLOR_TEXT_BUTTON,
    COLOR_TEXT
)


class ListToActualizate(CTkFrame):
    def __init__(self, master, **kwargs):
        kwargs.setdefault("fg_color", COLOR_BG_FRAMES)
        kwargs.setdefault("corner_radius", 0)
        super().__init__(master, **kwargs)

        self.selected = None
        self._queue = None
        self._running = False

        self.grid_columnconfigure(0, weight=1)

        self.title = sf.title(self, "Paso 2: Listas de precios a actualizar")
        self.title.grid(row=0, column=0, columnspan=2, sticky="ew")

        self.btn = sf.searchFileBtn(self, "Agregar listas de precios", self._getFiles)
        self.btn.grid(row=1, column=0, columnspan=2, sticky="ew")

        self.btnUpdate = CTkButton(
            master=self,
            width=60,
            height=40,
            border_spacing=8,
            text="Actualizar Listas",
            text_color=COLOR_TEXT_BUTTON,
            fg_color=COLOR_BG_BUTTON_U,
            command=self._update
        )
        self.btnUpdate.grid(row=2, column=0, columnspan=2, pady=(10, 10), sticky="n")

        # Progreso (se muestra solo mientras se actualiza)
        self.progress = CTkProgressBar(self)
        self.progress.set(0)
        self.status = CTkLabel(self, text="", text_color=COLOR_TEXT)

    # ------------------------------------------------------------------
    # Selección de archivos
    # ------------------------------------------------------------------
    def _getFiles(self):
        if self._running:
            return
        try:
            self.master.getObj().getFiles()
        except Exception:
            messagebox.showerror("Error", "No se pudieron agregar los archivos.",
                                 parent=self.winfo_toplevel())
            return
        self._showSelected()

    def _showSelected(self):
        # Destruimos el frame anterior para que no se apilen
        self._clearSelected()
        files = self.master.getObj().files
        if files:
            self.selected = SelectedSheets(self, files, on_delete=self._onDelete)
            self.selected.grid(row=3, column=0, columnspan=2, padx=20, pady=20, sticky="ew")

    def _clearSelected(self):
        if self.selected is not None:
            self.selected.destroy()
            self.selected = None

    def _onDelete(self, file):
        obj = self.master.getObj()
        obj.removeFile(file)  # sincroniza con Update.files
        if not obj.files:
            self.after(10, self._clearSelected)

    # ------------------------------------------------------------------
    # Actualización (en un hilo para no congelar la ventana)
    # ------------------------------------------------------------------
    def _update(self):
        if self._running:
            return
        obj = self.master.getObj()
        top = self.winfo_toplevel()

        try:
            obj.validate()
        except ValueError as e:
            messagebox.showwarning("Faltan datos", str(e), parent=top)
            return

        directory = obj.getDirectory()
        if not directory:
            return

        self._queue = queue.Queue()
        self._setRunning(True)
        threading.Thread(target=self._worker, args=(obj, directory), daemon=True).start()
        self.after(100, self._poll)

    def _worker(self, obj, directory):
        try:
            saved = obj.compareteList(
                directory,
                progress=lambda value, text: self._queue.put(("progress", value, text))
            )
            self._queue.put(("done", saved))
        except Exception as e:
            self._queue.put(("error", e))

    def _poll(self):
        top = self.winfo_toplevel()
        try:
            while True:
                msg = self._queue.get_nowait()
                kind = msg[0]

                if kind == "progress":
                    self.progress.set(msg[1])
                    self.status.configure(text=msg[2])

                elif kind == "done":
                    self._setRunning(False)
                    # Limpiamos la selección (datos y lista visual)
                    self.master.getObj().files = []
                    self._clearSelected()
                    messagebox.showinfo(
                        "Listo",
                        f"Se actualizaron {len(msg[1])} lista(s) correctamente.",
                        parent=top
                    )
                    return

                elif kind == "error":
                    self._setRunning(False)
                    error = msg[1]
                    if isinstance(error, PermissionError):
                        text = "No se pudo guardar. Cierre los archivos abiertos en Excel e intente de nuevo."
                    else:
                        text = str(error) or "Ocurrió un error inesperado."
                    messagebox.showerror("Error", text, parent=top)
                    return
        except queue.Empty:
            pass

        self.after(100, self._poll)

    def _setRunning(self, running):
        self._running = running
        if running:
            self.progress.set(0)
            self.status.configure(text="Iniciando...")
            self.progress.grid(row=4, column=0, columnspan=2, padx=20, pady=(0, 5), sticky="ew")
            self.status.grid(row=5, column=0, columnspan=2, padx=20, pady=(0, 15))
            self.btnUpdate.configure(state="disabled")
            self.btn.configure(state="disabled")
        else:
            self.progress.grid_remove()
            self.status.grid_remove()
            self.btnUpdate.configure(state="normal")
            self.btn.configure(state="normal")


class SelectedSheets(CTkFrame):
    def __init__(self, master, files, on_delete=None, **kwargs):
        kwargs.setdefault("fg_color", "#d3d3d3")
        super().__init__(master, **kwargs)

        self.on_delete = on_delete

        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=0)

        self.files = list(files) if files else []
        self._render_files()

    def _render_files(self):
        for widget in self.winfo_children():
            widget.destroy()

        for posRow, file in enumerate(self.files):
            txt = sf.textFiles(self, basename(file))
            txt.grid(row=posRow, column=0, padx=10, pady=10, sticky="ew")

            btnDel = sf.buttonDelate(self, lambda f=file: self._delFile(f))
            btnDel.configure(width=20, height=25)
            btnDel.grid(row=posRow, column=1, padx=10, pady=10, sticky="e")

    def _delFile(self, val):
        if val in self.files:
            self.files.remove(val)
            if self.files:
                self._render_files()
            if self.on_delete:
                self.on_delete(val)
