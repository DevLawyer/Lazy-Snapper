from __future__ import annotations

from rich.markup import escape
from textual.widgets import ListView, ListItem, Static

from lazy_snapper.snapper import Snapshot


TYPE_LABELS = {
    "single": "S",
    "pre": "PRE",
    "post": "PST",
}

TYPE_COLORS = {
    "single": "green",
    "pre": "yellow",
    "post": "blue",
}


class SnapshotItem(ListItem):
    def __init__(self, snapshot: Snapshot, **kwargs) -> None:
        self.snapshot = snapshot
        color = TYPE_COLORS.get(snapshot.type, "white")
        label = TYPE_LABELS.get(snapshot.type, snapshot.type.upper())
        desc = escape(snapshot.description) if snapshot.description else "[dim]—[/dim]"
        content = (
            f"[bold]#{snapshot.number:>4}[/bold] "
            f"[{color}]{label}[/{color}] "
            f"{desc}"
        )
        super().__init__(Static(content), **kwargs)


class SnapshotList(ListView):
    def __init__(self, **kwargs) -> None:
        super().__init__(**kwargs)
        self.border_title = ""

    def load_snapshots(self, snapshots: list[Snapshot]) -> None:
        self.clear()
        for snap in snapshots:
            self.append(SnapshotItem(snap))
        if snapshots:
            self.index = 0

    @property
    def selected_snapshot(self) -> Snapshot | None:
        if self.index is not None and 0 <= self.index < len(self.children):
            item = self.children[self.index]
            if isinstance(item, SnapshotItem):
                return item.snapshot
        return None
