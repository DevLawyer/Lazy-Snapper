from __future__ import annotations

from rich.markup import escape
from textual.app import ComposeResult
from textual.containers import Vertical
from textual.widgets import Static, TextArea
from textual.widget import Widget

from lazy_snapper.snapper import Snapshot, SnapperConfig
from lazy_snapper.i18n import _


class RightPanel(Vertical):
    def __init__(self, **kwargs) -> None:
        self._current_mode: str = "placeholder"
        self._current_data: dict = {}
        super().__init__(**kwargs)

    def compose(self) -> ComposeResult:
        self.border_title = _(" SELECCIONA UNA CONFIGURACIÓN ")
        yield Static(
            _("[dim]Selecciona una configuración en el panel izquierdo\n"
            "para ver sus snapshots y detalles.[/dim]"),
            id="right-body",
        )

    def refresh_language(self) -> None:
        mode = self._current_mode
        data = self._current_data
        if mode == "placeholder":
            self.show_placeholder()
        elif mode == "config":
            self.show_config(data["config"])
        elif mode == "snapshot":
            self.show_snapshot(data["snap"])
        elif mode == "diff":
            self.show_diff(data["num1"], data["num2"], data["content"])
        elif mode == "status":
            self.show_status(data["num1"], data["num2"], data["content"])

    def _set_body(self, content: Widget | str) -> None:
        container = self.query_one("#right-body")
        container.remove_children()
        if isinstance(content, str):
            container.mount(Static(content))
        else:
            container.mount(content)

    def show_placeholder(self) -> None:
        self._current_mode = "placeholder"
        self._current_data = {}
        self.border_title = _(" SELECCIONA UNA CONFIGURACIÓN ")
        self._set_body(
            _("[dim]Selecciona una configuración en el panel izquierdo\n"
            "para ver sus snapshots y detalles.[/dim]")
        )

    def show_config(self, config: SnapperConfig) -> None:
        self._current_mode = "config"
        self._current_data = {"config": config}
        lines = [
            _("[bold]CONFIGURACIÓN:[/bold] {name}").format(name=escape(config.name)),
            "",
            _("[bold]Subvolumen:[/bold] {subvol}").format(subvol=escape(config.subvolume)),
        ]
        self.border_title = _(" CONFIG: {name} ").format(name=escape(config.name))
        self._set_body("\n".join(lines))

    def show_snapshot(self, snap: Snapshot) -> None:
        self._current_mode = "snapshot"
        self._current_data = {"snap": snap}
        type_color = _type_color(snap.type)
        type_str = escape(snap.type.upper())
        date_str = escape(snap.date) if snap.date else "[dim]\u2014[/dim]"
        desc_str = escape(snap.description) if snap.description else "[dim]\u2014[/dim]"
        cleanup_str = escape(snap.cleanup) if snap.cleanup else "[dim]\u2014[/dim]"
        user_str = escape(snap.user) if snap.user else "[dim]\u2014[/dim]"

        lines = [
            _("[bold]#{number}[/bold]  [{color}]{type_upper}[/{color}]").format(
                number=snap.number, color=type_color, type_upper=type_str
            ),
            "",
            _("[bold]Fecha:[/bold]      {date}").format(date=date_str),
            _("[bold]Descripción:[/bold] {desc}").format(desc=desc_str),
            _("[bold]Cleanup:[/bold]    {cleanup}").format(cleanup=cleanup_str),
            _("[bold]Usuario:[/bold]    {user}").format(user=user_str),
        ]
        if snap.pre_number:
            lines.append(_("[bold]Pre #:[/bold]      {number}").format(number=snap.pre_number))
        if snap.post_number:
            lines.append(_("[bold]Post #:[/bold]     {number}").format(number=snap.post_number))
        if snap.userdata:
            lines.append("")
            lines.append(_("[bold]Userdata:[/bold]"))
            for k, v in snap.userdata.items():
                lines.append(_("  {key}: {value}").format(key=escape(k), value=escape(v)))
        self.border_title = _(" DETALLE: #{number} ({type}) ").format(number=snap.number, type=escape(snap.type.upper()))
        self._set_body("\n".join(lines))

    def show_diff(self, num1: int, num2: int, content: str) -> None:
        self._current_mode = "diff"
        self._current_data = {"num1": num1, "num2": num2, "content": content}
        self.border_title = _(" COMPARACIÓN: #{num1} .. #{num2} ").format(num1=num1, num2=num2)
        ta = TextArea(content, id="diff-textarea", read_only=True, show_line_numbers=True)
        self._set_body(ta)

    def show_status(self, num1: int, num2: int, content: str) -> None:
        self._current_mode = "status"
        self._current_data = {"num1": num1, "num2": num2, "content": content}
        self.border_title = _(" STATUS: #{num1} .. #{num2} ").format(num1=num1, num2=num2)
        ta = TextArea(content, id="diff-textarea", read_only=True, show_line_numbers=True)
        self._set_body(ta)


def _type_color(t: str) -> str:
    return {"single": "green", "pre": "yellow", "post": "blue"}.get(t, "white")
