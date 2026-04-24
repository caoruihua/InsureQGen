import csv
from src.csv_exporter import export_to_csv


def test_export_to_csv_creates_file(tmp_path):
    qa_list = [
        {"question": "Q1", "expect_answer": "A1", "source_text": "S1"},
        {"question": "Q2", "expect_answer": "A2", "source_text": "S2"},
    ]
    output_path = tmp_path / "test.csv"
    export_to_csv(qa_list, str(output_path))

    assert output_path.exists()
    with open(output_path, "r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        assert len(rows) == 2
        assert rows[0]["question"] == "Q1"
        assert rows[0]["expect_answer"] == "A1"
        assert rows[0]["source_text"] == "S1"


def test_export_empty_list(tmp_path):
    output_path = tmp_path / "empty.csv"
    export_to_csv([], str(output_path))
    assert output_path.exists()
    with open(output_path, "r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        assert len(rows) == 0
