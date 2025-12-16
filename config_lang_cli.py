#!/usr/bin/env python3
import sys
import argparse
from lark import Lark, Transformer, v_args
import yaml

# --- Grammar ---
GRAMMAR = r"""
    ?start: statement*

    ?statement: def_stmt
              | value

    def_stmt: "def" NAME "=" value

    ?value: NUMBER           -> number
          | const_ref
          | list
          | dict

    const_ref: "$" NAME "$"

    list: "(" "list" value+ ")"

    dict: "{" pair* "}"
    pair: NAME "=" value ";"

    NAME: /[_a-zA-Z]+/
    NUMBER: /[+-]?\d+(\.\d+)?([eE][+-]?\d+)?/

    COMMENT1: /!.*/
    COMMENT2: /#\[[\s\S]*?\]#/m

    %ignore COMMENT1
    %ignore COMMENT2
    %ignore /\s+/
"""

# --- Transformer ---
@v_args(inline=True)
class ConfigTransformer(Transformer):
    def __init__(self):
        self.consts = {}

    def number(self, tok):
        return float(tok)

    def const_ref(self, name):
        name = str(name)
        if name not in self.consts:
            raise ValueError(f"Неизвестная константа {name}")
        return self.consts[name]

    def list(self, *values):
        return list(values)

    def pair(self, name, value):
        return (str(name), value)

    def dict(self, *pairs):
        return dict(pairs)

    def def_stmt(self, name, value):
        self.consts[str(name)] = value
        return None

    def start(self, *stmts):
        vals = [s for s in stmts if s is not None]
        return vals[0] if len(vals) == 1 else vals

# --- CLI ---
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('-i', '--input', help="Path to input config file")
    ap.add_argument('-o', '--output', required=True, help="Path to output YAML file")
    args = ap.parse_args()

    if args.input:
        with open(args.input, 'r', encoding='utf-8') as f:
            text = f.read()
    else:
        text = sys.stdin.read()

    parser = Lark(GRAMMAR, parser="lalr")
    tree = parser.parse(text)
    data = ConfigTransformer().transform(tree)

    with open(args.output, 'w', encoding='utf-8') as f:
        yaml.safe_dump(data, f, allow_unicode=True)

if __name__ == '__main__':
    main()
