from __future__ import annotations

from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical
from textual.screen import ModalScreen
from textual.widgets import Button, Input, Label, Select, Static

from lazy_snapper.i18n import _
from lazy_snapper.snapper import create_snapshot


class CreateSnapshotDialog(ModalScreen[bool]):
    def __init__(self, config: str) -> None:
        self._config = config
        super().__init__()

    def compose(self) -> ComposeResult:
        yield Vertical(
            Label(_("[bold]Crear Snapshot[/bold]"), classes="dialog-title"),
            Static(_("Config: [bold]{config}[/bold]").format(config=self._config)),
            Input(placeholder=_("Descripción (opcional)"), id="desc-input"),
            Select(
                [(t, t) for t in ("single", "pre", "post")],
                prompt=_("Tipo de snapshot"),
                value="single",
                id="type-select",
            ),
            Select(
                [
                    (_("Ninguno"), ""),
                    (_("Number"), "number"),
                    (_("Timeline"), "timeline"),
                    (_("Empty pre-post"), "empty-pre-post"),
                ],
                prompt=_("Algoritmo de limpieza"),
                value="",
                id="cleanup-select",
            ),
            Horizontal(
                Button(_("Cancelar"), variant="default", id="cancel-btn"),
                Button(_("Crear"), variant="primary", id="create-btn"),
                classes="dialog-buttons",
            ),
            classes="dialog",
        )

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "cancel-btn":
            self.dismiss(False)
        elif event.button.id == "create-btn":
            self._do_create()

    def _do_create(self) -> None:
        desc = self.query_one("#desc-input", Input).value
        snap_type = self.query_one("#type-select", Select).value
        cleanup = self.query_one("#cleanup-select", Select).value
        if snap_type is None:
            snap_type = "single"
        if cleanup is None:
            cleanup = ""
        try:
            create_snapshot(self._config, str(snap_type), desc, str(cleanup))
            self.dismiss(True)
        except RuntimeError as e:
            self.query_one(".dialog-title", Label).update(_("[red]Error: {error}[/red]").format(error=e))
