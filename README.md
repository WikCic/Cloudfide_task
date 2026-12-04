# Virtual columns in a pandas DataFrame

`add_virtual_column(df, role, new_column)` returns a copy of a DataFrame with an extra column calculated from an expression such as `quantity * price`.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Running the tests

```bash
pytest
```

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