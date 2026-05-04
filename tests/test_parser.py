from zhihu_hot.models import HotTopic
from zhihu_hot.parser import _parse_heat_text, parse_hot_list

from .conftest import SAMPLE_API_RESPONSE


def test_parse_full_response():
    topics = parse_hot_list(SAMPLE_API_RESPONSE)
    assert len(topics) == 3

    first = topics[0]
    assert first.rank == 1
    assert first.id == 12345678
    assert first.title == "如何评价某热门事件？"
    assert first.heat_value == 806
    assert first.answer_count == 234
    assert first.label_type == "hot"
    assert first.is_debut is False


def test_parse_yi_heat():
    topics = parse_hot_list(SAMPLE_API_RESPONSE)
    second = topics[1]
    assert second.heat_value == 15000
    assert second.is_debut is True


def test_parse_missing_optional_fields():
    topics = parse_hot_list(SAMPLE_API_RESPONSE)
    third = topics[2]
    assert third.excerpt == ""
    assert third.answer_count == 0
    assert third.follower_count == 0
    assert third.label_type == "new"


def test_parse_empty_data():
    topics = parse_hot_list({"data": []})
    assert topics == []


def test_parse_heat_text_wan():
    text, value = _parse_heat_text("806 万热度")
    assert value == 806


def test_parse_heat_text_yi():
    text, value = _parse_heat_text("1.5 亿热度")
    assert value == 15000


def test_parse_heat_text_decimal_wan():
    text, value = _parse_heat_text("12.3 万热度")
    assert value == 12


def test_parse_heat_text_unknown():
    text, value = _parse_heat_text("unknown")
    assert value == 0
    assert text == "unknown"


def test_rank_ordering():
    topics = parse_hot_list(SAMPLE_API_RESPONSE)
    ranks = [t.rank for t in topics]
    assert ranks == [1, 2, 3]
