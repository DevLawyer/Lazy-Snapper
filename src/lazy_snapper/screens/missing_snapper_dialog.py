from __future__ import annotations

import shlex
import subprocess
from pathlib import Path

from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical
from textual.screen import ModalScreen
from textual.widgets import Button, Label, Static

from lazy_snapper.i18n import _


INSTALL_COMMANDS: dict[str, str] = {
    "fedora": "sudo dnf install -y snapper",
    "rhel": "sudo dnf install -y snapper",
    "centos": "sudo dnf install -y snapper",
    "ubuntu": "sudo apt install -y snapper",
    "debian": "sudo apt install -y snapper",
    "arch": "sudo pacman -S --noconfirm snapper",
    "manjaro": "sudo pacman -S --noconfirm snapper",
    "opensuse": "sudo zypper install -y snapper",
    "suse": "sudo zypper install -y snapper",
}


def _detect_distro() -> str:
    try:
        os_release = Path("/etc/os-release").read_text()
        for line in os_release.splitlines():
            if line.startswith("ID="):
                return line.split("=", 1)[1].strip().strip("\"'")
    except (FileNotFoundError, OSError):
        pass
    return "unknown"


def _install_command() -> str:
    distro = _detect_distro()
    return INSTALL_COMMANDS.get(distro, "")


def _distro_display_name() -> str:
    try:
        os_release = Path("/etc/os-release").read_text()
        for line in os_release.splitlines():
            if line.startswith("PRETTY_NAME="):
                return line.split("=", 1)[1].strip().strip("\"'")
    except (FileNotFoundError, OSError):
        pass
    return "Linux"


class MissingSnapperDialog(ModalScreen[bool]):
    def __init__(self) -> None:
        self._installed = False
        super().__init__()

    def compose(self) -> ComposeResult:
        cmd = _install_command()
        distro = _distro_display_name()

        yield Vertical(
            Label(_("[bold red]snapper no encontrado[/bold red]"), classes="dialog-title"),
            Static(
                _("[bold]lazy-snapper[/bold] necesita [bold]snapper[/bold] "
                  "para gestionar snapshots.\n\n"
                  "snapper no está instalado en este sistema ({distro}).")
                .format(distro=distro)
            ),
            Static(""),
            Static(_("Comando de instalación:")),
            Static(f"[reverse] {cmd or _('No detectado — instala snapper manualmente')} [/reverse]", id="install-cmd"),
            Static(""),
            Horizontal(
                Button(_("Salir"), variant="error", id="exit-btn"),
                Button(_("Instalar"), variant="primary", id="install-btn", disabled=not cmd),
                classes="dialog-buttons",
            ),
            classes="dialog",
        )

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "exit-btn":
            self.dismiss(self._installed)
        elif event.button.id == "install-btn":
            if self._installed:
                self.dismiss(True)
            else:
                self._do_install()

    def _do_install(self) -> None:
        cmd = _install_command()
        if not cmd:
            self.dismiss(False)
            return

        self.query_one("#install-btn", Button).disabled = True
        self.query_one("#install-btn", Button).label = _("Instalando…")
        self.query_one(".dialog-title", Label).update(
            _("[bold yellow]Instalando snapper…[/bold yellow]")
        )

        try:
            result = subprocess.run(
                shlex.split(cmd),
                capture_output=True,
                text=True,
                timeout=120,
            )
            if result.returncode == 0:
                self._installed = True
                self.query_one(".dialog-title", Label).update(
                    _("[bold green]snapper instalado correctamente[/bold green]")
                )
                self.query_one("#install-btn", Button).label = _("Continuar")
                self.query_one("#install-btn", Button).disabled = False
            else:
                error_msg = result.stderr.strip() or _("Error desconocido")
                self.query_one(".dialog-title", Label).update(
                    _("[bold red]Error al instalar[/bold red]")
                )
                self.query_one("#install-cmd", Static).update(
                    f"[red]{error_msg}[/red]"
                )
                self.query_one("#install-btn", Button).label = _("Reintentar")
                self.query_one("#install-btn", Button).disabled = False
        except subprocess.TimeoutExpired:
            self.query_one(".dialog-title", Label).update(
                _("[bold red]La instalación expiró (2 min)[/bold red]")
            )
            self.query_one("#install-btn", Button).label = _("Reintentar")
            self.query_one("#install-btn", Button).disabled = False
        except (FileNotFoundError, PermissionError) as e:
            self.query_one("#install-cmd", Static).update(
                f"[red]{e}[/red]"
            )
            self.query_one("#install-btn", Button).label = _("Reintentar")
            self.query_one("#install-btn", Button).disabled = False
