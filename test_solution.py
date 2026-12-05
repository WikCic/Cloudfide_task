import pandas as pd

from solution import add_virtual_column


def make_df():
    return pd.DataFrame({"quantity": [10, 3], "price": [10, 1], "discount": [5, 0]})


def test_example_from_task():
    result = add_virtual_column(make_df(), "quantity * price", "total")
    assert list(result["total"]) == [100, 3]


def test_chained_operations():
    result = add_virtual_column(make_df(), "quantity * price - discount", "revenue")
    assert list(result["revenue"]) == [95, 3]


def test_parentheses():
    result = add_virtual_column(make_df(), "(quantity - discount) * price", "x")
    assert list(result["x"]) == [50, 3]


def test_input_is_not_modified():
    df = make_df()
    add_virtual_column(df, "quantity * price", "total")
    assert list(df.columns) == ["quantity", "price", "discount"]


def test_existing_column_is_overwritten():
    result = add_virtual_column(make_df(), "quantity + price", "discount")
    assert list(result["discount"]) == [20, 4]


def test_invalid_input_returns_empty():
    df = make_df()
    cases = [
        ("", "total"),
        ("quantity /", "total"),
        ("quantity / price", "total"),
        ("quantity * 2", "total"),
        ("quantity * missing", "total"),
        ("__import__('os')", "total"),
        ("quantity * price", ""),
        ("quantity * price", "total_1"),
        ("quantity * price", "to tal"),
        (None, "total"),
    ]
    for role, new_column in cases:
        assert add_virtual_column(df, role, new_column).empty, (role, new_column)


def test_invalid_unused_column_name_returns_empty():
    df = pd.DataFrame(
        {
            "quantity": [10, 3],
            "price": [10, 1],
            "invalid column": [1, 2],
        }
    )

    result = add_virtual_column(df, "quantity * price", "total")

    assert result.empty


def test_non_dataframe_input_returns_empty():
    result = add_virtual_column({"quantity": [10, 3]}, "quantity * price", "total")

    assert result.empty
