from __future__ import annotations

from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical
from textual.screen import ModalScreen
from textual.widgets import Button, Label, Static

from lazy_snapper.snapper import Snapshot, delete_snapshot


class DeleteConfirmDialog(ModalScreen[bool]):
    def __init__(self, config: str, snapshot: Snapshot) -> None:
        self._config = config
        self._snapshot = snapshot
        super().__init__()

    def compose(self) -> ComposeResult:
        yield Vertical(
            Label("[bold red]Confirmar eliminación[/bold red]", classes="dialog-title"),
            Static(f"Config: [bold]{self._config}[/bold]"),
            Static(f"Snapshot [bold]#{self._snapshot.number}[/bold] - {self._snapshot.description or 'sin descripción'}"),
            Static(f"Tipo: {self._snapshot.type.upper()}  Fecha: {self._snapshot.date or '—'}"),
            Horizontal(
                Button("Cancelar", variant="primary", id="cancel-btn"),
                Button("Eliminar", variant="error", id="delete-btn"),
                classes="dialog-buttons",
            ),
            classes="dialog",
        )

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "cancel-btn":
            self.dismiss(False)
        elif event.button.id == "delete-btn":
            try:
                delete_snapshot(self._config, self._snapshot.number)
                self.dismiss(True)
            except RuntimeError as e:
                self.query_one(".dialog-title", Label).update(f"[red]Error: {e}[/red]")
