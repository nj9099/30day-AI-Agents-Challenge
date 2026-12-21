import encodings
from ingestion import load_text_file

import pytest

def test_text_loading(tmp_path):

    sample_file = tmp_path/"sample.txt"
    sample_file.write_text("This is a sample text file for testing document loading.\n\n"
        "It has multiple lines so loaders can exercise plain .txt ingestion.\n", 
        encoding="utf-8")

    # with open(sample_file, "w") as f:
    #     f.write("This is a sample text file for testing document loading.\n\n"
    #     "It has multiple lines so loaders can exercise plain .txt ingestion.\n")

    result = load_text_file(
            sample_file
        )
        
    assert result == (
        "This is a sample text file for testing document loading.\n\n"
        "It has multiple lines so loaders can exercise plain .txt ingestion.\n"
    )

def test_text_loading_removes_bom(tmp_path):
    temp_file = tmp_path/"example.txt"
    temp_file.write_text("\ufeffThis is a sample text file for testing document loading.\n\n"
        "It has multiple lines so loaders can exercise plain .txt ingestion.\n",
        encoding="utf-8")
    result = load_text_file(
            temp_file
        )
    assert not result.startswith("\ufeff")

def test_missing_file(tmp_path):
    temp_file = tmp_path/"sample.txt"
    
    with pytest.raises(FileNotFoundError):
        load_text_file(
            temp_file
        )
