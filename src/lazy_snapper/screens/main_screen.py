from __future__ import annotations

from typing import Any

import os

from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical
from textual.screen import Screen
from textual.widgets import Button, ListView, Static

from lazy_snapper.snapper import (
    Snapshot,
    SnapperConfig,
    list_configs,
    list_snapshots,
)
from lazy_snapper.widgets.config_list import ConfigList
from lazy_snapper.widgets.snapshot_list import SnapshotList
from lazy_snapper.widgets.right_panel import RightPanel
from lazy_snapper.screens.create_dialog import CreateSnapshotDialog
from lazy_snapper.screens.delete_dialog import DeleteConfirmDialog
from lazy_snapper.screens.diff_select_dialog import DiffSelectDialog
from lazy_snapper.screens.edit_dialog import EditSnapshotDialog
from lazy_snapper.screens.settings_screen import SettingsScreen
from lazy_snapper.i18n import _


class MainScreen(Screen):
    def __init__(self) -> None:
        self._configs: list[SnapperConfig] = []
        self._snapshots: list[Snapshot] = []
        super().__init__()

    def compose(self) -> ComposeResult:
        yield Horizontal(
            Static("LAZY-SNAPPER", id="header-title"),
            id="header-bar",
        )
        yield Static(id="sudo-warning")
        yield Horizontal(
            Vertical(
                ConfigList(id="config-list"),
                SnapshotList(id="snap-list"),
                classes="sidebar",
            ),
            RightPanel(id="right-panel"),
            classes="main-horizontal",
        )
        yield Horizontal(
            Button(_("[n] Nuevo"), id="create-btn"),
            Button(_("[e] Editar"), id="edit-btn"),
            Button(_("[c] Comparar"), id="diff-btn"),
            Button(_("[supr] Eliminar"), id="delete-btn"),
            Button(_("[r] Refrescar"), id="refresh-btn"),
            Button(_("[-] SETTINGS"), id="settings-btn"),
            Button(_("[q] Salir"), id="quit-btn"),
            id="action-box",
        )

    def on_mount(self) -> None:
        self.query_one("#config-list", ConfigList).border_title = _(" CONFIGURACIONES ")
        self.query_one("#snap-list", SnapshotList).border_title = _(" SNAPSHOTS ")
        self.query_one("#action-box", Horizontal).border_title = _(" ACCIONES ")
        if os.geteuid() != 0:
            self.query_one("#sudo-warning", Static).update(
                _("[bold yellow]⚠ Ejecuta con sudo para acceso completo:[/bold yellow] [reverse]sudo lzs[/reverse]")
            )
        self._load_configs()

    def on_screen_resume(self) -> None:
        if self.app._language_changed:
            self.app._language_changed = False
            self._refresh_ui()

    def _refresh_ui(self) -> None:
        self.query_one("#config-list", ConfigList).border_title = _(" CONFIGURACIONES ")
        self.query_one("#snap-list", SnapshotList).border_title = _(" SNAPSHOTS ")
        self.query_one("#action-box", Horizontal).border_title = _(" ACCIONES ")
        buttons = {
            "create-btn": _("[n] Nuevo"),
            "edit-btn": _("[e] Editar"),
            "diff-btn": _("[c] Comparar"),
            "delete-btn": _("[supr] Eliminar"),
            "refresh-btn": _("[r] Refrescar"),
            "settings-btn": _("[-] SETTINGS"),
            "quit-btn": _("[q] Salir"),
        }
        for bid, label in buttons.items():
            self.query_one(f"#{bid}", Button).label = label
        if os.geteuid() != 0:
            self.query_one("#sudo-warning", Static).update(
                _("[bold yellow]⚠ Ejecuta con sudo para acceso completo:[/bold yellow] [reverse]sudo lzs[/reverse]")
            )
        self.query_one(RightPanel).refresh_language()

    def _load_configs(self) -> None:
        try:
            self._load_configs_impl()
        except RuntimeError as e:
            self.query_one(RightPanel).show_placeholder()
            self.app.notify(_("[red]Error: {error}[/red]").format(error=e))

    def _load_configs_impl(self) -> None:
        self._configs = list_configs()
        self.query_one(ConfigList).load_configs(self._configs)
        if not self._configs:
            self.query_one(RightPanel).show_placeholder()

    def _load_snapshots(self, config: str) -> None:
        try:
            self._load_snapshots_impl(config)
        except RuntimeError as e:
            self.app.notify(_("[red]Error: {error}[/red]").format(error=e))

    def _load_snapshots_impl(self, config: str) -> None:
        snapshot_list = self.query_one("#snap-list", SnapshotList)
        self._snapshots = list_snapshots(config)
        snapshot_list.load_snapshots(self._snapshots)
        if self._snapshots:
            self._on_snapshot_selected(self._snapshots[0])
        else:
            self.query_one(RightPanel).show_config(
                next((c for c in self._configs if c.name == config), None)
                or SnapperConfig(config, "?")
            )

    def _on_config_selected(self, config: SnapperConfig) -> None:
        self._load_snapshots(config.name)

    def _on_snapshot_selected(self, snap: Snapshot) -> None:
        self.query_one(RightPanel).show_snapshot(snap)

    def on_list_view_highlighted(self, event: ListView.Highlighted) -> None:
        if not event.item:
            return
        if event.list_view.id == "config-list":
            if hasattr(event.item, "config"):
                self._on_config_selected(event.item.config)
        elif event.list_view.id == "snap-list":
            if hasattr(event.item, "snapshot"):
                self._on_snapshot_selected(event.item.snapshot)

    def on_button_pressed(self, event: Button.Pressed) -> None:
        bid = event.button.id
        if bid == "settings-btn":
            self.app.push_screen(SettingsScreen())
        elif bid == "create-btn":
            self._action_create()
        elif bid == "edit-btn":
            self._action_edit()
        elif bid == "diff-btn":
            self._action_diff()
        elif bid == "delete-btn":
            self._action_delete()
        elif bid == "refresh-btn":
            self._action_refresh()
        elif bid == "quit-btn":
            self.app.exit()

    def _get_selected_config(self) -> str | None:
        cl = self.query_one(ConfigList)
        cfg = cl.selected_config
        return cfg.name if cfg else None

    def _get_selected_snapshot(self) -> Snapshot | None:
        sl = self.query_one(SnapshotList)
        return sl.selected_snapshot

    def _action_create(self) -> None:
        config = self._get_selected_config()
        if not config:
            self.app.notify(_("[red]Selecciona una configuración primero[/red]"))
            return
        self.app.push_screen(CreateSnapshotDialog(config), self._on_create_result)

    def _action_edit(self) -> None:
        config = self._get_selected_config()
        snap = self._get_selected_snapshot()
        if not config or not snap:
            self.app.notify(_("[red]Selecciona un snapshot primero[/red]"))
            return
        self.app.push_screen(EditSnapshotDialog(config, snap), self._on_edit_result)

    def _action_diff(self) -> None:
        config = self._get_selected_config()
        snap = self._get_selected_snapshot()
        if not config or not snap:
            self.app.notify(_("[red]Selecciona un snapshot primero[/red]"))
            return
        self.app.push_screen(
            DiffSelectDialog(config, snap, self._snapshots),
            self._on_diff_result,
        )

    def _action_delete(self) -> None:
        config = self._get_selected_config()
        snap = self._get_selected_snapshot()
        if not config or not snap:
            self.app.notify(_("[red]Selecciona un snapshot primero[/red]"))
            return
        self.app.push_screen(DeleteConfirmDialog(config, snap), self._on_delete_result)

    def _action_refresh(self) -> None:
        self._load_configs()
        self.app.notify(_("[green]Recargado[/green]"))

    def _on_create_result(self, created: bool) -> None:
        if created:
            config = self._get_selected_config()
            if config:
                self._load_snapshots(config)
            self.app.notify(_("[green]Snapshot creado[/green]"))

    def _on_edit_result(self, saved: bool) -> None:
        if saved:
            config = self._get_selected_config()
            if config:
                self._load_snapshots(config)
            self.app.notify(_("[green]Snapshot actualizado[/green]"))

    def _on_delete_result(self, deleted: bool) -> None:
        if deleted:
            config = self._get_selected_config()
            if config:
                self._load_snapshots(config)
            self.app.notify(_("[green]Snapshot eliminado[/green]"))

    def _on_diff_result(self, result: tuple[Any, ...]) -> None:
        if result and result[0]:
            _, num1, num2, mode, content = result
            panel = self.query_one(RightPanel)
            if mode == "diff":
                panel.show_diff(num1, num2, content)
            else:
                panel.show_status(num1, num2, content)

    def key_n(self) -> None:
        self._action_create()

    def key_e(self) -> None:
        self._action_edit()

    def key_c(self) -> None:
        self._action_diff()

    def key_r(self) -> None:
        self._action_refresh()

    def key_delete(self) -> None:
        self._action_delete()

    def key_q(self) -> None:
        self.app.exit()
