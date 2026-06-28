from __future__ import annotations

from rich.markup import escape
from textual.app import ComposeResult
from textual.containers import Vertical
from textual.widgets import Static, TextArea
from textual.widget import Widget

from lazy_snapper.snapper import Snapshot, SnapperConfig


class RightPanel(Vertical):
    def __init__(self, **kwargs) -> None:
        super().__init__(**kwargs)

    def compose(self) -> ComposeResult:
        self.border_title = " SELECCIONA UNA CONFIGURACIÓN "
        yield Static(
            "[dim]Selecciona una configuración en el panel izquierdo\n"
            "para ver sus snapshots y detalles.[/dim]",
            id="right-body",
        )

    def _set_body(self, content: Widget | str) -> None:
        container = self.query_one("#right-body")
        container.remove_children()
        if isinstance(content, str):
            container.mount(Static(content))
        else:
            container.mount(content)

    def show_placeholder(self) -> None:
        self.border_title = " SELECCIONA UNA CONFIGURACIÓN "
        self._set_body(
            "[dim]Selecciona una configuración en el panel izquierdo\n"
            "para ver sus snapshots y detalles.[/dim]"
        )

    def show_config(self, config: SnapperConfig) -> None:
        lines = [
            f"[bold]CONFIGURACIÓN:[/bold] {escape(config.name)}",
            "",
            f"[bold]Subvolumen:[/bold] {escape(config.subvolume)}",
        ]
        self.border_title = f" CONFIG: {escape(config.name)} "
        self._set_body("\n".join(lines))

    def show_snapshot(self, snap: Snapshot) -> None:
        lines = [
            f"[bold]#{snap.number}[/bold]  [{_type_color(snap.type)}]{escape(snap.type.upper())}[/{_type_color(snap.type)}]",
            "",
            f"[bold]Fecha:[/bold]      {escape(snap.date) if snap.date else '[dim]—[/dim]'}",
            f"[bold]Descripción:[/bold] {escape(snap.description) if snap.description else '[dim]—[/dim]'}",
            f"[bold]Cleanup:[/bold]    {escape(snap.cleanup) if snap.cleanup else '[dim]—[/dim]'}",
            f"[bold]Usuario:[/bold]    {escape(snap.user) if snap.user else '[dim]—[/dim]'}",
        ]
        if snap.pre_number:
            lines.append(f"[bold]Pre #:[/bold]      {snap.pre_number}")
        if snap.post_number:
            lines.append(f"[bold]Post #:[/bold]     {snap.post_number}")
        if snap.userdata:
            lines.append("")
            lines.append("[bold]Userdata:[/bold]")
            for k, v in snap.userdata.items():
                lines.append(f"  [dim]{escape(k)}:[/dim] {escape(v)}")
        self.border_title = f" DETALLE: #{snap.number} ({escape(snap.type.upper())}) "
        self._set_body("\n".join(lines))

    def show_diff(self, num1: int, num2: int, content: str) -> None:
        self.border_title = f" COMPARACIÓN: #{num1} .. #{num2} "
        ta = TextArea(content, id="diff-textarea", read_only=True, show_line_numbers=True)
        self._set_body(ta)

    def show_status(self, num1: int, num2: int, content: str) -> None:
        self.border_title = f" STATUS: #{num1} .. #{num2} "
        ta = TextArea(content, id="diff-textarea", read_only=True, show_line_numbers=True)
        self._set_body(ta)


def _type_color(t: str) -> str:
    return {"single": "green", "pre": "yellow", "post": "blue"}.get(t, "white")
