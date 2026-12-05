import ast
import operator
import re

import pandas as pd


NAME_PATTERN = re.compile(r"[A-Za-z_]+")

OPERATIONS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
}


def calculate(node, df):
    if isinstance(node, ast.Name):
        if not NAME_PATTERN.fullmatch(node.id) or node.id not in df.columns:
            raise ValueError("Invalid column name")

        return df[node.id]

    if isinstance(node, ast.BinOp) and type(node.op) in OPERATIONS:
        left = calculate(node.left, df)
        right = calculate(node.right, df)

        return OPERATIONS[type(node.op)](left, right)

    raise ValueError("Unsupported expression")


def add_virtual_column(df: pd.DataFrame, role: str, new_column: str) -> pd.DataFrame:

    if not isinstance(df, pd.DataFrame):
        return pd.DataFrame([])

    if not isinstance(role, str) or not isinstance(new_column, str):
        return pd.DataFrame([])

    if not NAME_PATTERN.fullmatch(new_column):
        return pd.DataFrame([])

    if not all(
        isinstance(column, str) and NAME_PATTERN.fullmatch(column)
        for column in df.columns
    ):
        return pd.DataFrame([])

    try:
        tree = ast.parse(role.strip(), mode="eval")
        values = calculate(tree.body, df)

    except (SyntaxError, ValueError, TypeError):
        return pd.DataFrame([])

    result = df.copy()
    result[new_column] = values

    return result
