from __future__ import annotations

from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical
from textual.screen import ModalScreen
from textual.widgets import Button, Input, Label, Static

from lazy_snapper.snapper import Snapshot, modify_snapshot


class EditSnapshotDialog(ModalScreen[bool]):
    def __init__(self, config: str, snapshot: Snapshot) -> None:
        self._config = config
        self._snapshot = snapshot
        super().__init__()

    def compose(self) -> ComposeResult:
        yield Vertical(
            Label("[bold]Editar Snapshot[/bold]", classes="dialog-title"),
            Static(f"Snapshot [bold]#{self._snapshot.number}[/bold]"),
            Static(f"Descripción actual: {self._snapshot.description or '[dim]—[/dim]'}"),
            Input(
                value=self._snapshot.description or "",
                placeholder="Nueva descripción",
                id="desc-input",
            ),
            Horizontal(
                Button("Cancelar", variant="default", id="cancel-btn"),
                Button("Guardar", variant="primary", id="save-btn"),
                classes="dialog-buttons",
            ),
            classes="dialog",
        )

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "cancel-btn":
            self.dismiss(False)
        elif event.button.id == "save-btn":
            self._do_save()

    def _do_save(self) -> None:
        desc = self.query_one("#desc-input", Input).value
        try:
            modify_snapshot(self._config, self._snapshot.number, description=desc)
            self.dismiss(True)
        except RuntimeError as e:
            self.query_one(".dialog-title", Label).update(f"[red]Error: {e}[/red]")
