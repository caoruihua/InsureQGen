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
    # All chapter and article headings are now split independently
    assert len(chapters) == 6
    assert chapters[0][0] == "第一章 保险合同构成"
    assert chapters[1][0] == "第一条 合同组成本保险合同由保险单..."
    assert chapters[3][0] == "第二章 保险责任"


def test_split_article_only():
    text = "第一条 总则\n这是总则内容。\n第二条 责任\n这是责任内容。"
    chapters = split_into_chapters(text)
    assert len(chapters) == 2
    assert chapters[0][0] == "第一条 总则"


def test_empty_text():
    chapters = split_into_chapters("")
    assert chapters == []


def test_split_chinese_numeral_headings():
    text = """
一、 您与我们订立的合同
这部分讲的是本合同包括哪些部分。
1 合同构成
合同由条款、保险单等构成。
2 合同成立与生效
合同成立日期在保险单上载明。

二、 我们保什么
这部分讲的是保障内容。
3 保险期间
保险期间由您与我们约定。
"""
    chapters = split_into_chapters(text)
    assert len(chapters) == 5
    assert chapters[0][0] == "一、 您与我们订立的合同"
    assert chapters[1][0] == "1 合同构成"
    assert chapters[2][0] == "2 合同成立与生效"
    assert chapters[3][0] == "二、 我们保什么"
    assert chapters[4][0] == "3 保险期间"


def test_split_hierarchical_numbered_headings():
    text = """
1 总则
这是总则内容。
1.1 细则
这是细则内容。
1.1.1 补充条款
这是补充条款内容。
2 保险责任
这是保险责任内容。
"""
    chapters = split_into_chapters(text)
    assert len(chapters) == 4
    assert chapters[0][0] == "1 总则"
    assert chapters[1][0] == "1.1 细则"
    assert chapters[2][0] == "1.1.1 补充条款"
    assert chapters[3][0] == "2 保险责任"
