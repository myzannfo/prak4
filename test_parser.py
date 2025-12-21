import pytest
from main import parse_config, to_toml

def test_number():
    result = parse_config("dict(X = 42)")
    assert result == {"X": 42}

def test_nested_dict():
    input_text = """
    dict(
        SERVER = dict(
            PORT = 8080,
            TIMEOUT = 30
        )
    )
    """
    result = parse_config(input_text)
    assert isinstance(result["SERVER"], dict)
    assert result["SERVER"]["PORT"] == 8080
    assert result["SERVER"]["TIMEOUT"] == 30

def test_constants():
    input_text = """
    var PORT := 8080
    dict(SERVER = dict(PORT = ${PORT}))
    """
    result = parse_config(input_text)
    assert result["SERVER"]["PORT"] == 8080

def test_comments():
    input_text = """
    :: Комментарий
    dict(KEY = 100)
    """
    result = parse_config(input_text)
    assert result == {"KEY": 100}

if __name__ == "__main__":
    pytest.main()