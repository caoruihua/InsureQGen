from unittest.mock import Mock
from src.qa_generator import generate_qa_for_chapter


def test_generate_qa_returns_list():
    mock_client = Mock()
    mock_response = Mock()
    mock_response.choices = [
        Mock(message=Mock(content='''[
            {"question": "Q1", "expect_answer": "A1", "source_text": "S1"}
        ]'''))
    ]
    mock_client.chat.completions.create.return_value = mock_response

    result = generate_qa_for_chapter(
        client=mock_client,
        model="deepseek-chat",
        chapter_title="第一章",
        chapter_content="条款内容",
        system_prompt="你是一个保险专家",
        questions_count=1,
    )

    assert isinstance(result, list)
    assert len(result) == 1
    assert result[0]["question"] == "Q1"
    assert result[0]["expect_answer"] == "A1"
    assert result[0]["source_text"] == "S1"


def test_generate_qa_handles_api_error():
    mock_client = Mock()
    mock_client.chat.completions.create.side_effect = Exception("API Error")

    result = generate_qa_for_chapter(
        client=mock_client,
        model="deepseek-chat",
        chapter_title="第一章",
        chapter_content="条款内容",
        system_prompt="你是一个保险专家",
        questions_count=1,
    )

    assert result == []
