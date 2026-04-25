from src.chapter_splitter import split_into_chapters


def test_split_standard_chapters():
    text = """
第一章 保险合同构成
第一条 合同组成本保险合同由保险单...
第二条 合同生效本合同自签发之日起生效。

第二章 保险责任
第三条 保险期间本合同的保险期间为终身。
第四条 保险责任在本合同有效期内...
"""
    chapters = split_into_chapters(text)
    assert len(chapters) == 2
    assert chapters[0][0] == "第一章 保险合同构成"
    assert "第一条" in chapters[0][1]
    assert chapters[1][0] == "第二章 保险责任"


def test_split_article_only():
    text = "第一条 总则\n这是总则内容。\n第二条 责任\n这是责任内容。"
    chapters = split_into_chapters(text)
    assert len(chapters) == 2
    assert chapters[0][0] == "第一条 总则"


def test_empty_text():
    chapters = split_into_chapters("")
    assert chapters == []
