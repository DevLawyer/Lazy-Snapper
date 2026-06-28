# lazy-snapper

TUI aesthetic para gestionar snapshots de Snapper en Linux.

## Tech Stack

- **Lenguaje:** Python 3.12+
- **TUI Framework:** [Textual](https://textual.textualize.io/)
- **Backend:** Subprocess a `snapper` CLI con salida JSON/machine-readable

## Estructura del proyecto

```
lazy-snapper/
├── src/lazy_snapper/
│   ├── __init__.py
│   ├── __main__.py
│   ├── app.py              # App Textual, CSS, bindings globales
│   ├── config.py           # Config persistente (~/.config/lazy-snapper/)
│   ├── i18n.py             # Motor multi-idioma (es/en)
│   ├── snapper.py          # Wrapper de comandos snapper
│   ├── themes.py           # Definiciones de temas
│   ├── locale/
│   │   ├── es.json         # Traducciones español (base)
│   │   └── en.json         # Traducciones inglés
│   ├── screens/
│   │   ├── main_screen.py     # Layout: sidebar + right panel + action bar
│   │   ├── create_dialog.py   # Modal crear snapshot
│   │   ├── delete_dialog.py   # Modal confirmar borrado
│   │   ├── diff_select_dialog.py # Modal elegir snapshot para diff
│   │   ├── edit_dialog.py     # Modal editar descripción
│   │   └── settings_screen.py # ⚙️ Selector de temas / idioma
│   └── widgets/
│       ├── config_list.py     # Lista de configs en sidebar
│       ├── snapshot_list.py   # Lista de snapshots en sidebar
│       └── right_panel.py     # Panel derecho (detalle / diff)
├── Makefile
├── install.sh
├── pyproject.toml
├── requirements.txt
└── README.md
```

## Layout

```
┌─ LAZY-SNAPPER ──────────────────────────────────────────── ⚙️ ─┐
├────────────────────────┬────────────────────────────────────────┤
│  CONFIGURACIONES       │  DETALLE / DIFF / STATUS              │
│  ┌──────────────────┐  │                                        │
│  │  root   /         │  │  Cambia según selección:              │
│  │  home   /home     │  │  • Config → info de config           │
│  └──────────────────┘  │  • Snapshot → detalle completo        │
│  SNAPSHOTS             │  • Comparar → diff/status             │
│  ┌──────────────────┐  │                                        │
│  │  #1  S  desc...   │  │                                        │
│  │  #2  PRE desc...  │  │                                        │
│  │  #3  PST desc...  │  │                                        │
│  └──────────────────┘  │                                        │
├────────────────────────┴────────────────────────────────────────┤
│  [n] Nuevo  [e] Editar  [c] Comparar  [supr] Eliminar          │
│  [r] Refrescar  [q] Salir                                      │
└─────────────────────────────────────────────────────────────────┘
```

## Features (Roadmap)

### MVP v0.1.0
- [x] Definición del proyecto
- [x] Listar configuraciones de snapper
- [x] Ver snapshots de cada configuración (tipo, fecha, descripción, cleanup)
- [x] Crear snapshot (pre/post/single con descripción y algoritmo cleanup)
- [x] Eliminar snapshot (con confirmación)
- [x] Editar descripción de snapshot
- [x] Ver diff/status entre snapshots (archivos modificados)
- [x] Selector de temas (⚙️)
- [x] Multi-idioma (español / inglés) con selector en ⚙️
- [x] Instalación vía pip, pipx, Makefile, install.sh
- [ ] Gestión de configs (ver/editar `set-config`)

### Atajos de teclado
| Tecla | Acción |
|-------|--------|
| `↑↓` | Navegar listas |
| `Tab` | Ciclar focus (Configs → Snapshots → Acciones) |
| `n` | Nuevo snapshot |
| `e` | Editar descripción |
| `c` | Comparar snapshots |
| `Supr` | Eliminar snapshot |
| `r` | Refrescar |
| `q` | Salir |
| Click ⚙️ | Abrir selector de temas |

### Futuro
- [ ] Comparativa de espacio usado entre snapshots
- [ ] Seleccionar rango de snapshots para eliminar
- [ ] Modo monitoreo (snapper auto)
- [ ] Ayuda integrada con tecla `?`
- [ ] Deshacer cambios (undochange) desde la TUI
- [x] Diálogo TUI para autenticación sudo (`sudo -v` con caché de credenciales)
- [ ] Más opciones en ⚙️ (editor, toolbars, etc.)

### Permisos

La app se puede ejecutar sin root para navegar y ver información.
Para operaciones que modifican snapshots (crear, eliminar, editar, diff),
**snapper** necesita permisos de root.

Si ejecutas `lzs` sin sudo, las operaciones que requieran root fallarán
con un mensaje de error. Ejecuta `sudo lzs` para funcionalidad completa.

## Instalación

**Requisitos:** Python ≥ 3.12, [snapper](https://github.com/openSUSE/snapper).

### Opción 1 — pipx (recomendada)

```bash
pipx install .
```

### Opción 2 — pip

```bash
pip install --user .
# Asegúrate de que ~/.local/bin esté en tu PATH:
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc
source ~/.bashrc
```

### Opción 3 — install.sh

```bash
chmod +x install.sh
./install.sh
```

### Opción 4 — Makefile

```bash
make install
```

## Uso

```bash
# Desde terminal:
lazy-snapper
# o su alias corto:
lzs
# Para funcionalidad completa:
sudo lzs
```
