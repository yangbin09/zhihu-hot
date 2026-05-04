import re

from .models import HotTopic


def parse_hot_list(raw_data: dict) -> list[HotTopic]:
    data = raw_data.get("data", [])
    topics: list[HotTopic] = []

    for idx, item in enumerate(data, start=1):
        target = item.get("target", {})
        detail_text = item.get("detail_text", "")

        heat_text, heat_value = _parse_heat_text(detail_text)

        children = item.get("children", [])
        label_type = None
        if children:
            label_type = children[0].get("label_type") if children else None

        topics.append(
            HotTopic(
                rank=idx,
                id=target.get("id", 0),
                title=target.get("title", ""),
                url=target.get("url", ""),
                heat_text=heat_text,
                heat_value=heat_value,
                excerpt=target.get("excerpt", ""),
                answer_count=target.get("answer_count", 0),
                follower_count=target.get("follower_count", 0),
                comment_count=target.get("comment_count", 0),
                is_debut=item.get("is_debut", False),
                label_type=label_type,
                thumbnail=target.get("thumbnail", ""),
            )
        )

    return topics


def _parse_heat_text(detail_text: str) -> tuple[str, int]:
    text = detail_text.strip()

    match = re.match(r"([\d.]+)\s*亿热度", text)
    if match:
        return text, int(float(match.group(1)) * 10000)

    match = re.match(r"([\d.]+)\s*万热度", text)
    if match:
        return text, int(float(match.group(1)))

    return text, 0
