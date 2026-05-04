import csv
import json
from dataclasses import asdict
from pathlib import Path

from rich.console import Console
from rich.table import Table

from .models import HotTopic


def format_console(topics: list[HotTopic], limit: int = 50) -> None:
    console = Console()
    table = Table(title="🔥 知乎热榜", show_lines=True)
    table.add_column("排名", style="bold cyan", width=4, justify="right")
    table.add_column("标题", max_width=45)
    table.add_column("热度", justify="right", width=10)
    table.add_column("标签", width=6)
    table.add_column("回答", justify="right", width=6)

    for t in topics[:limit]:
        label = ""
        if t.label_type == "hot":
            label = "[bold red]HOT[/]"
        elif t.label_type == "new":
            label = "[green]NEW[/]"
        if t.is_debut and not label:
            label = "[yellow]NEW[/]"

        table.add_row(
            str(t.rank),
            t.title,
            f"{t.heat_value}万",
            label,
            str(t.answer_count),
        )

    console.print(table)


def format_json(topics: list[HotTopic], filepath: str) -> None:
    path = Path(filepath)
    path.parent.mkdir(parents=True, exist_ok=True)
    data = [asdict(t) for t in topics]
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def format_csv(topics: list[HotTopic], filepath: str) -> None:
    path = Path(filepath)
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = [
        "rank", "id", "title", "url", "heat_text", "heat_value",
        "excerpt", "answer_count", "follower_count", "comment_count",
        "is_debut", "label_type", "thumbnail",
    ]
    with path.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for t in topics:
            writer.writerow(asdict(t))
