SAMPLE_API_RESPONSE = {
    "data": [
        {
            "target": {
                "id": 12345678,
                "title": "如何评价某热门事件？",
                "url": "https://www.zhihu.com/question/12345678",
                "excerpt": "这是一个关于某事件的讨论",
                "answer_count": 234,
                "follower_count": 5678,
                "comment_count": 90,
                "thumbnail": "",
            },
            "detail_text": "806 万热度",
            "is_debut": False,
            "children": [{"label_type": "hot"}],
        },
        {
            "target": {
                "id": 87654321,
                "title": "新出现的话题是什么？",
                "url": "https://www.zhihu.com/question/87654321",
                "excerpt": "",
                "answer_count": 12,
                "follower_count": 345,
                "comment_count": 5,
                "thumbnail": "https://example.com/img.jpg",
            },
            "detail_text": "1.5 亿热度",
            "is_debut": True,
            "children": [],
        },
        {
            "target": {
                "id": 11111111,
                "title": "没有详情的话题",
                "url": "https://www.zhihu.com/question/11111111",
            },
            "detail_text": "456 万热度",
            "children": [{"label_type": "new"}],
        },
    ]
}
