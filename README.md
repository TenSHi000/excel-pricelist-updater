# Excel Pricelist Updater

Aplicación de escritorio desarrollada en **Python** con **CustomTkinter** y **openpyxl** para automatizar la actualización de listas de precios en Excel a partir de un archivo de inventario.

---

## Contexto y problema que resuelve

En esquemas de distribución (**Almacén → Distribuidores → Tiendas**), cada actualización periódica de inventario obliga a revisar manualmente múltiples listas de precios (por tipo de cliente o descuento) para identificar qué productos ya no tienen existencia.

Esta aplicación automatiza ese proceso:

1. **Lee** el archivo de inventario actualizado proporcionado por almacén.
2. **Compara** las existencias contra una o varias listas de precios en Excel.
3. **Resalta** automáticamente en rojo y negrita las filas de los productos agotados o inexistentes en inventario, manteniendo intactas las listas limpias de productos disponibles.

---

## Características principales

* **Validación del inventario base:** verifica que el archivo seleccionado cumpla con el formato esperado antes de procesar.
* **Procesamiento por lotes:** permite cargar múltiples listas de precios simultáneamente (`.xlsx`, `.xlsm`, `.xltx`, `.xltm`) y eliminar archivos de la selección antes de ejecutar.
* **Interfaz responsiva con barra de progreso:** ejecuta el análisis y guardado en un hilo secundario (`threading`) para evitar que la ventana se congele con archivos grandes.
* **Formato inteligente en Excel:** detecta celdas combinadas y bloques por fila para aplicar el resaltado en rojo sin romper el diseño original de las tablas.
* **Exportación segura:** guarda las nuevas listas actualizadas en la carpeta de destino seleccionada sin sobrescribir los archivos originales.

---

## Estructura del proyecto

```text
excel-pricelist-updater/
├── core/
│   └── update_lists.py              # Lógica de lectura de inventario, comparación y estilo en Excel
├── gui/
│   ├── assets/
│   │   └── trash-icon.png           # Íconos de la interfaz
│   ├── components/
│   │   ├── lists_to_actualizate.py  # Selector de listas, cola de proceso y barra de progreso
│   │   └── update_list_frame.py     # Selector y validador del inventario base
│   ├── styles/
│   │   ├── colors.py                # Paleta de colores de la aplicación
│   │   └── factories.py             # Componentes reutilizables de interfaz
│   └── app.py                       # Ventana principal (CustomTkinter)
├── main.py                          # Punto de entrada de la aplicación
├── requirements.txt                 # Dependencias del proyecto
└── .gitignore
```

---

## Tecnologías utilizadas

* **Python 3**
* **Tkinter / CustomTkinter** — Interfaz gráfica moderna de escritorio.
* **openpyxl** — Lectura, análisis de estilos y modificación de libros de Excel.
* **Pillow** — Manejo de imágenes e íconos en la interfaz.

---

## Instalación y uso

1. **Clona el repositorio:**

   ```bash
   git clone [https://github.com/TenSHi000/excel-pricelist-updater.git](https://github.com/TenSHi000/excel-pricelist-updater.git)
   cd excel-pricelist-updater
   ```

2. **Crea y activa un entorno virtual:**

   ```bash
   python -m venv .venv
   ```

   * **En Windows:**
```bash
.venv\Scripts\activate
```
   * **En macOS / Linux:**
```bash
source .venv/bin/activate
```

3. **Instala las dependencias:**

   ```bash
   pip install -r requirements.txt
   ```

4. **Ejecuta la aplicación:**

   ```bash
   python main.py
   ```

---

## Flujo de uso en la aplicación

1. **Paso 1 — Inventario actualizado:** haz clic en **Seleccionar inventario** y elige el archivo de Excel con las existencias actuales.
2. **Paso 2 — Listas de precios a actualizar:** haz clic en **Agregar listas de precios** y selecciona una o varias listas.
3. **Actualizar:** presiona **Actualizar Listas**, elige la carpeta donde se guardarán los resultados y espera a que finalice la barra de progreso.
