import pandas as pd

from pipeline import run

RAW = """Order ID,Region,Product,Quantity ,Unit Price,Discount,Order Date
SO-10001,North,Mouse,2,29.50,,2026-01-02
SO-10001,North,Mouse,2,29.50,,2026-01-02
SO-10002, south ,Headset,2,"119,00",10.00,2026-01-03
SO-10003,north,Mouse,1,,,2026-01-03
Order ID,Region,Product,Quantity ,Unit Price,Discount,Order Date
SO-10004,East,Keyboard,-1,89.00,,2026-01-04
SO-10005,West,Mouse,1 000,29.50,,2026-01-05
TOTAL,,,1004,500.00,,
"""


def test_pipeline_end_to_end(tmp_path):
    src = tmp_path / "sales.csv"
    dst = tmp_path / "revenue_by_region.csv"
    src.write_text(RAW)

    run(src, dst)

    result = pd.read_csv(dst)
    assert list(result.columns) == ["region", "revenue"]
    assert result.set_index("region")["revenue"].to_dict() == {
        "East": -89.0,
        "North": 88.5,
        "South": 228.0,
        "West": 29500.0,
    }


def test_real_file(tmp_path):
    dst = tmp_path / "out.csv"
    run("sales.csv", dst)

    result = pd.read_csv(dst).set_index("region")["revenue"]
    assert list(result.index) == ["Central", "East", "North", "South", "West"]
    assert round(result.sum(), 2) == 2570247.03
    assert round(result["North"], 2) == 665897.52


def test_pipeline_rejects_multiple_prices_for_same_product(tmp_path):
    raw = """Order ID,Region,Product,Quantity ,Unit Price,Discount,Order Date
SO-10001,North,Mouse,2,29.50,,2026-01-02
SO-10002,North,Mouse,1,35.00,,2026-01-03
SO-10003,North,Mouse,1,,,2026-01-04
"""

    src = tmp_path / "sales.csv"
    dst = tmp_path / "output.csv"
    src.write_text(raw)

    import pytest

    with pytest.raises(ValueError, match="multiple different unit prices"):
        run(src, dst)


def test_pipeline_rejects_unfillable_price(tmp_path):
    raw = """Order ID,Region,Product,Quantity ,Unit Price,Discount,Order Date
SO-10001,North,Mouse,2,,,2026-01-02
"""

    src = tmp_path / "sales.csv"
    dst = tmp_path / "output.csv"
    src.write_text(raw)

    import pytest

    with pytest.raises(ValueError, match="cannot be inferred"):
        run(src, dst)
