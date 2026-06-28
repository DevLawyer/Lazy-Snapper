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
│   ├── snapper.py          # Wrapper de comandos snapper
│   ├── themes.py           # Definiciones de temas
│   ├── screens/
│   │   ├── main_screen.py     # Layout: sidebar + right panel + action bar
│   │   ├── create_dialog.py   # Modal crear snapshot
│   │   ├── delete_dialog.py   # Modal confirmar borrado
│   │   ├── diff_select_dialog.py # Modal elegir snapshot para diff
│   │   ├── edit_dialog.py     # Modal editar descripción
│   │   └── settings_screen.py # ⚙️ Selector de temas
│   └── widgets/
│       ├── config_list.py     # Lista de configs en sidebar
│       ├── snapshot_list.py   # Lista de snapshots en sidebar
│       └── right_panel.py     # Panel derecho (detalle / diff)
├── pyproject.toml
├── requirements.txt
└── proyecto.md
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

La app pide la contraseña sudo **una vez** al inicio mediante un diálogo TUI.
Usa `sudo -v` para autenticar y cachear las credenciales (~5 min).
No almacena la contraseña en memoria.

## Instalación

```bash
pip install lazy-snapper
```

## Uso

```bash
# Desde terminal:
lazy-snapper
# o su alias corto:
lzs
```

> **⚠️ PATH:** Si el comando no se encuentra, asegúrate de que `~/.local/bin` esté en tu `PATH`.
> Añade esto a tu `~/.bashrc` o `~/.zshrc`:
> ```bash
> export PATH="$HOME/.local/bin:$PATH"
> ```
>
> *Pendiente: script de instalación que configure el PATH automáticamente.*
