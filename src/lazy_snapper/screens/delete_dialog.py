from __future__ import annotations

from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical
from textual.screen import ModalScreen
from textual.widgets import Button, Label, Static

from lazy_snapper.i18n import _
from lazy_snapper.snapper import Snapshot, delete_snapshot


class DeleteConfirmDialog(ModalScreen[bool]):
    def __init__(self, config: str, snapshot: Snapshot) -> None:
        self._config = config
        self._snapshot = snapshot
        super().__init__()

    def compose(self) -> ComposeResult:
        yield Vertical(
            Label(_("[bold red]Confirmar eliminación[/bold red]"), classes="dialog-title"),
            Static(_("Config: [bold]{config}[/bold]").format(config=self._config)),
            Static(_("Snapshot [bold]#{number}[/bold] - {desc}").format(
                number=self._snapshot.number,
                desc=self._snapshot.description or _("sin descripción"),
            )),
            Static(_("Tipo: {type}  Fecha: {date}").format(
                type=self._snapshot.type.upper(),
                date=self._snapshot.date or "\u2014",
            )),
            Horizontal(
                Button(_("Cancelar"), variant="primary", id="cancel-btn"),
                Button(_("Eliminar"), variant="error", id="delete-btn"),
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
                self.query_one(".dialog-title", Label).update(_("[red]Error: {error}[/red]").format(error=e))
