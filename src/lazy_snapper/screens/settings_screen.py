from __future__ import annotations

from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical
from textual.screen import ModalScreen
from textual.widgets import Button, Label, Select, Static

from lazy_snapper.themes import THEMES


class SettingsScreen(ModalScreen[None]):
    def compose(self) -> ComposeResult:
        options = [(name, tid) for tid, name in THEMES]
        current = self.app.theme

        yield Vertical(
            Label("[bold]Configuración[/bold]", classes="dialog-title"),
            Static("Selecciona un tema:"),
            Select(
                options,
                prompt="Tema",
                value=current,
                id="theme-select",
            ),
            Horizontal(
                Button("Cerrar", id="close-btn"),
                classes="dialog-buttons",
            ),
            classes="dialog",
        )

    def on_select_changed(self, event: Select.Changed) -> None:
        if event.select.id == "theme-select" and event.value:
            self.app.theme = str(event.value)
            self.app.persist_config()

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "close-btn":
            self.dismiss()
