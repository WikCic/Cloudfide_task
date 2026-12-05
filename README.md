# Virtual columns in a pandas DataFrame

`add_virtual_column(df, role, new_column)` returns a copy of a DataFrame with an extra column calculated from an expression such as `quantity * price`. `pipeline.py` uses it to compute the revenue per region from `sales.csv`.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Running

```bash
python pipeline.py  
pytest
```

The pipeline also prints how many rows each cleaning step affected.

## Usage

```python
import pandas as pd
from solution import add_virtual_column

df = pd.DataFrame({"quantity": [10, 3], "price": [10, 1]})
add_virtual_column(df, "quantity * price", "total")
```

If `role` or any column label is invalid, an empty DataFrame is returned.

## Assumptions

- `add_virtual_column` does not use `eval()`. The expression is parsed with `ast`, and only column names, `+`, `-`, `*` and parentheses are accepted.
- Numbers in the expression, unary minus and other operators (e.g. `/`, `&`) make the role invalid, so an empty DataFrame is returned.
- Only `new_column` and the columns used in `role` are validated. Other column labels in `df` are ignored.
- If `new_column` already exists in `df`, it is overwritten in the returned copy. The input DataFrame is never modified.
- The example in the task shows `price_total`, but the call uses `total`. I treated this as a typo and use the name passed in `new_column`.
- A role may also be a single column name (e.g. `quantity`), in which case that column is copied under the new name.
- Rows whose order ID does not look like `SO-<digits>` (the repeated header and the `TOTAL` row) are not orders and are removed.
- Only fully identical rows are treated as duplicates. No order ID appears twice with different data.
- Negative quantities are treated as returns and kept, so they reduce the revenue of their region.
- Quantities written with a space (`1 762`) are read as 1762. These four values are far above the usual range of 1 to 40 and may be data entry errors, but this cannot be decided from the data, so they are kept. Together they make up about 12.6% of the total revenue (324,349 of 2,570,247). They are the reason North has the highest revenue: without these rows its total would be about 459 thousand, lower than South.
- Every product has a single unit price in the file, so a missing price is filled with the price of the same product.
- Revenue is `quantity * unit_price - discount`, with an empty discount counted as 0. Totals are rounded to 2 decimals.

## Problems found in sales.csv

| # | Problem | Rows affected | How it was handled |
|---|---------|---------------|--------------------|
| 1 | Column names contain capital letters and spaces, `Quantity ` has a trailing space | all rows (7 of 7 columns renamed) | Renamed to lowercase snake_case, e.g. `unit_price` |
| 2 | A repeated header row and a `TOTAL` summary row inside the data | 2 | Removed, they are not orders |
| 3 | Fully duplicated rows | 5 | Removed, the first copy is kept |
| 4 | Region has stray spaces and mixed case (`' South'`, `'EAST'`) | 15 | Stripped and title-cased |
| 5 | Quantity has a space as thousands separator (`1 762`) | 4 | Space removed |
| 6 | Unit price has a decimal comma (`39,90`) | 7 | Replaced with a decimal point |
| 7 | Missing unit price | 4 | Filled with the price of the same product |
| 8 | Empty discount | 959 | Set to 0, as stated in the task |
| 9 | Negative quantity | 6 | Kept, treated as returns |

After cleaning, 1500 order lines remain.
