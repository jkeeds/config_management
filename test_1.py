import pytest
from lark import Lark
from config_lang_cli import GRAMMAR, ConfigTransformer
from lark.visitors import VisitError

parser = Lark(GRAMMAR, parser="lalr")

def parse(text):
    tree = parser.parse(text)
    return ConfigTransformer().transform(tree)

def test_number():
    assert parse("1.0e2") == 100.0

def test_list():
    assert parse("(list 1.0e1 2.0e1)") == [10.0, 20.0]

def test_dict():
    text = "{ a = 1.0e0; b = 2.0e0; }"
    assert parse(text) == {"a": 1.0, "b": 2.0}

def test_nested():
    text = "{ a = (list 1.0e0 2.0e0); }"
    assert parse(text) == {"a": [1.0, 2.0]}

def test_const_def_and_use():
    text = "def X = 1.0e1 $X$"
    assert parse(text) == 10.0

def test_unknown_const():
    with pytest.raises(VisitError) as exc_info:
        parse("$X$")
    assert "Неизвестная константа X" in str(exc_info.value)
    
def test_comments():
    text = "! comment\n#[ block comment ]# 1.0e0"
    assert parse(text) == 1.0
