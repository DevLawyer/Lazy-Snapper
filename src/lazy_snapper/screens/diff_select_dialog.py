from __future__ import annotations

from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical
from textual.screen import ModalScreen
from textual.widgets import Button, Label, Select, Static

from lazy_snapper.i18n import _
from lazy_snapper.snapper import Snapshot, get_status, get_diff


class DiffSelectDialog(ModalScreen[bool]):
    def __init__(
        self,
        config: str,
        source_snapshot: Snapshot,
        all_snapshots: list[Snapshot],
    ) -> None:
        self._config = config
        self._source = source_snapshot
        self._snapshots = all_snapshots
        self._result: str | None = None
        self._num1: int | None = None
        self._num2: int | None = None
        self._mode: str | None = None
        super().__init__()

    def compose(self) -> ComposeResult:
        options = [
            (str(s.number), f"#{s.number} - {s.description or s.date or '—'} ({s.type})")
            for s in self._snapshots
            if s.number != self._source.number
        ]
        yield Vertical(
            Label(_("[bold]Comparar snapshots[/bold]"), classes="dialog-title"),
            Static(_("Origen: [bold]#{number}[/bold] — {desc}").format(
                number=self._source.number,
                desc=self._source.description or _("sin descripción"),
            )),
            Select(
                options,
                prompt=_("Selecciona snapshot destino"),
                id="target-select",
            ),
            Horizontal(
                Button(_("Cancelar"), variant="default", id="cancel-btn"),
                Button(_("Status"), variant="primary", id="status-btn"),
                Button(_("Diff completo"), variant="primary", id="diff-btn"),
                classes="dialog-buttons",
            ),
            classes="dialog",
        )

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "cancel-btn":
            self.dismiss((False, None, None, None))
            return

        target_val = self.query_one("#target-select", Select).value
        if target_val is None:
            self.app.notify(_("[red]Selecciona un snapshot destino[/red]"))
            return

        target_num = int(str(target_val))
        try:
            if event.button.id == "status-btn":
                content = get_status(self._config, self._source.number, target_num)
                mode = "status"
            elif event.button.id == "diff-btn":
                content = get_diff(self._config, self._source.number, target_num)
                mode = "diff"
            else:
                return
            self.dismiss((True, self._source.number, target_num, mode, content))
        except RuntimeError as e:
            self.app.notify(_("[red]Error: {error}[/red]").format(error=e))
