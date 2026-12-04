import datetime
import re
from copy import copy
from os.path import join, basename

from openpyxl import load_workbook
from openpyxl.cell.cell import MergedCell
from openpyxl.styles.colors import Color
from openpyxl.utils import coordinate_to_tuple
from tkinter.filedialog import askopenfilename, askdirectory

EXCEL_TYPES = [("Archivos de Excel", "*.xlsx *.xlsm *.xltx *.xltm")]
FILL_PRODUCT = "FFE7E6E6"
COLOR_RED = "FFFF0000"
MESES = [
    "Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio",
    "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"
]


class Update:

    def __init__(self):
        self.files = []
        self.updatedList = None
        self.productsRef = None

    # ------------------------------------------------------------------
    # Selección de archivos
    # ------------------------------------------------------------------
    def getUpdatedList(self):
        """Pide el archivo de la lista actualizada y lo devuelve (o None si se cancela)."""
        file = askopenfilename(
            title="Seleccione la lista actualizada",
            filetypes=EXCEL_TYPES
        )
        return file or None

    def getFiles(self):
        files = askopenfilename(
            title="Seleccione las listas a actualizar",
            filetypes=EXCEL_TYPES,
            multiple=True
        )
        if not files:
            return
        self.files = list(files)

    def removeFile(self, file):
        """Quita un archivo de la lista de archivos a actualizar."""
        if file in self.files:
            self.files.remove(file)

    def getDirectory(self):
        return askdirectory(title="Guardar nuevas listas actualizadas")

    # ------------------------------------------------------------------
    # Lista de referencia (inventario)
    # ------------------------------------------------------------------
    @staticmethod
    def __toNumber(value):
        """Devuelve (numero, era_numero). Vacíos o textos cuentan como 0."""
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            return float(value), True
        if isinstance(value, str):
            try:
                return float(value.strip().replace(",", ".")), True
            except ValueError:
                return 0.0, False
        return 0.0, False

    def getProductsFromRef(self, file):
        """
        Lee la lista actualizada (inventario). Solo si el archivo es válido
        guarda `updatedList` y `productsRef`; si no, lanza ValueError.
        """
        wb = load_workbook(file, data_only=True)
        try:
            sheet = wb.active
            ref_products = {}
            numbers_found = False
            for idProduct, available in zip(sheet['A'], sheet['D']):
                if idProduct.fill and idProduct.fill.start_color and idProduct.fill.start_color.rgb == FILL_PRODUCT:
                    val = idProduct.value
                    if val is None:
                        continue
                    amount, is_number = self.__toNumber(available.value)
                    ref_products[str(val).strip().upper()] = amount
                    numbers_found = numbers_found or is_number
        finally:
            wb.close()

        if not ref_products or not numbers_found:
            raise ValueError("El archivo no tiene el formato esperado de lista actualizada.")

        self.updatedList = file
        self.productsRef = ref_products

    # ------------------------------------------------------------------
    # Hojas
    # ------------------------------------------------------------------
    def __getProductsFromSheet(self, sheet):
        """Extrae los productos y coordenadas DE UNA SOLA HOJA"""
        products_in_sheet = []
        for col in ['A', 'J', 'I', 'H']:
            for idProducts in sheet[col]:
                if idProducts.fill and idProducts.fill.start_color and idProducts.fill.start_color.rgb == FILL_PRODUCT:
                    val = idProducts.value
                    if val is not None:
                        val_clean = str(val).strip().upper()
                        products_in_sheet.append((val_clean, idProducts.coordinate))
        return products_in_sheet

    def __drawRow(self, Firstcell, sheet):
        start_row, start_col = coordinate_to_tuple(Firstcell)
        max_col = sheet.max_column

        # 1. Cuántas filas abarca la celda combinada inicial
        num_filas = 1
        for merged_range in sheet.merged_cells.ranges:
            if Firstcell in merged_range:
                num_filas = (merged_range.max_row - merged_range.min_row) + 1
                break

        # 2. Pintar cada fila del producto
        for offset_row in range(num_filas):
            actual_row = start_row + offset_row
            actual_column = start_col

            while actual_column <= max_col:
                cell = sheet.cell(row=actual_row, column=actual_column)

                # Si es una sub-celda combinada, estilizamos la celda principal
                cell_to_style = cell
                if isinstance(cell, MergedCell):
                    for merged_range in sheet.merged_cells.ranges:
                        if cell.coordinate in merged_range:
                            cell_to_style = sheet.cell(row=merged_range.min_row, column=merged_range.min_col)
                            break

                nuevo_font = copy(cell_to_style.font)
                nuevo_font.bold = True
                nuevo_font.color = Color(rgb=COLOR_RED)
                cell_to_style.font = nuevo_font

                # Salida horizontal: sin borde derecho terminó el bloque
                if not cell.border or not cell.border.right or cell.border.right.style is None:
                    break

                actual_column += 1

    # ------------------------------------------------------------------
    # Guardado
    # ------------------------------------------------------------------
    def __newBook(self, book, originalPath, numBook, directory, usedNames):
        mes_actual = MESES[datetime.datetime.now().month - 1]

        # El porcentaje se toma del nombre del archivo original (ej. "... 26%.xlsx")
        match = re.search(r"(\d{1,3})\s*%", basename(originalPath))
        label = f"{match.group(1)}%" if match else f"Lista {numBook + 1}"

        nameBook = f"Nueva LISTAS DE PRECIOS {mes_actual} {label}"
        candidate, counter = nameBook, 2
        while candidate in usedNames:
            candidate = f"{nameBook} ({counter})"
            counter += 1
        usedNames.add(candidate)

        path = join(directory, f"{candidate}.xlsx")
        book.template = False  # si venía de una plantilla (.xltx) se guarda como libro normal
        book.save(path)
        return path

    # ------------------------------------------------------------------
    # Proceso principal
    # ------------------------------------------------------------------
    def validate(self):
        if not self.productsRef:
            raise ValueError("Primero seleccione la lista actualizada.")
        if not self.files:
            raise ValueError("Agregue al menos una lista a actualizar.")

    def compareteList(self, directory, progress=None):
        """
        Marca en rojo los productos sin existencia y guarda las nuevas listas.
        `progress(valor_0_a_1, texto)` es opcional. Devuelve las rutas guardadas.
        """
        self.validate()
        if not directory:
            raise ValueError("Seleccione una carpeta para guardar las listas.")

        def report(value, text):
            if progress:
                progress(value, text)

        total = len(self.files)
        saved, usedNames = [], set()

        for numBook, path in enumerate(self.files):
            name = basename(path)
            try:
                book = load_workbook(path)
            except Exception as e:
                raise ValueError(f"No se pudo abrir «{name}»: {e}")

            try:
                sheets = book.worksheets
                for numSheet, sheet in enumerate(sheets):
                    report((numBook + numSheet / len(sheets)) / total,
                           f"{name} — hoja {numSheet + 1}/{len(sheets)}")

                    for product, coordinateP in self.__getProductsFromSheet(sheet):
                        if product not in self.productsRef or self.productsRef[product] <= 0:
                            self.__drawRow(coordinateP, sheet)

                saved.append(self.__newBook(book, path, numBook, directory, usedNames))
            finally:
                book.close()

        report(1.0, "Listo")
        return saved
