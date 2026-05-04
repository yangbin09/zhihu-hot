import json
import csv
from pathlib import Path

from zhihu_hot.models import HotTopic
from zhihu_hot.output import format_console, format_csv, format_json
from zhihu_hot.parser import parse_hot_list

from .conftest import SAMPLE_API_RESPONSE

TOPICS = parse_hot_list(SAMPLE_API_RESPONSE)


def test_json_output(tmp_path: Path):
    filepath = tmp_path / "hot.json"
    format_json(TOPICS, str(filepath))

    data = json.loads(filepath.read_text(encoding="utf-8"))
    assert len(data) == 3
    assert data[0]["title"] == "如何评价某热门事件？"
    assert data[1]["heat_value"] == 15000


def test_csv_output(tmp_path: Path):
    filepath = tmp_path / "hot.csv"
    format_csv(TOPICS, str(filepath))

    with filepath.open(encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    assert len(rows) == 3
    assert rows[0]["title"] == "如何评价某热门事件？"
    assert rows[1]["heat_value"] == "15000"


def test_console_format(capsys):
    format_console(TOPICS)
    captured = capsys.readouterr()
    assert "知乎热榜" in captured.out
