from dataclasses import dataclass
from typing import Optional


@dataclass
class HotTopic:
    rank: int
    id: int
    title: str
    url: str
    heat_text: str
    heat_value: int
    excerpt: str
    answer_count: int = 0
    follower_count: int = 0
    comment_count: int = 0
    is_debut: bool = False
    label_type: Optional[str] = None
    thumbnail: Optional[str] = None
