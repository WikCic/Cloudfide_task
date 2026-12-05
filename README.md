# Virtual columns in a pandas DataFrame

This project implements a function for adding calculated columns to pandas DataFrames and uses it in a data cleaning pipeline to calculate sales revenue by region.

## Project structure

```text
Cloudfide_task/
├── solution.py
├── pipeline.py
├── sales.csv
├── revenue_by_region.csv
├── test_virtual_column.py
├── test_solution.py
├── test_pipeline.py
├── requirements.txt
├── README.md
└── .gitignore
```

## Setup

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Running the pipeline

Run the data cleaning and revenue calculation pipeline:

```bash
python pipeline.py
```

The pipeline reads `sales.csv`, cleans the data, calculates revenue using `add_virtual_column`, and writes the aggregated results to `revenue_by_region.csv`.

The pipeline also prints how many rows were affected by each cleaning step.

## Running tests

Run all tests with a single command:

```bash
pytest -v
```

The test suite includes the provided sample tests, additional unit tests for `add_virtual_column`, and tests for the data processing pipeline.

## Usage

```python
import pandas as pd
from solution import add_virtual_column

df = pd.DataFrame({
    "quantity": [10, 3],
    "price": [10, 1]
})

result = add_virtual_column(df, "quantity * price", "total")
```

The function returns a copy of the original DataFrame with the calculated column.

If the expression, column names, or input arguments are invalid, an empty DataFrame is returned.

## Assumptions and implementation decisions

### Virtual column function

- The expression is parsed using Python's `ast` module instead of `eval()` to avoid executing arbitrary code.
- Only column names, addition (`+`), subtraction (`-`), multiplication (`*`), and parentheses are supported.
- Numeric literals, unary operators, division, and other unsupported operations make the expression invalid.
- All existing DataFrame column labels and the new column name must contain only ASCII letters (A-Z, a-z) and underscores.
- If the new column name already exists, it is overwritten in the returned copy.
- The original DataFrame is never modified.
- A single column name can also be used as an expression, in which case its values are copied to the new column.
- The example in the task shows `price_total`, although the function call uses `total`. I treated this as a typo and use the name provided through `new_column`.

### Data cleaning and revenue calculation

- Rows whose order ID does not match `SO-<digits>` are not considered valid order lines and are removed.
- Only fully identical rows are treated as duplicates. No order ID appears twice with different data.
- Region names are stripped of surrounding whitespace and converted to title case.
- Spaces in quantity values are treated as thousands separators and removed.
- Decimal commas in unit prices are replaced with decimal points.
- Each product is expected to have a single known unit price in the dataset. Missing prices are filled using the known price of the same product.
- If a product has multiple different known prices, the pipeline raises a `ValueError` rather than choosing a price arbitrarily.
- If a missing unit price cannot be inferred from another row, the pipeline also raises a `ValueError`.
- Empty discounts are treated as zero, as they represent orders without a discount.
- Negative quantities are treated as returns and kept, so they reduce the revenue of their respective regions.
- Revenue is calculated as `quantity * unit_price - discount`.
- Regional revenue totals are rounded to two decimal places.

## Problems found in sales.csv

| # | Problem | Rows affected | How it was handled |
|---|---------|---------------|--------------------|
| 1 | Column names contain capital letters and spaces, including a trailing space in `Quantity ` | All rows (7 of 7 columns renamed) | Normalized to lowercase snake_case, e.g. `unit_price` |
| 2 | A repeated header row and a `TOTAL` summary row inside the data | 2 | Removed using order ID validation |
| 3 | Fully duplicated rows | 5 | Removed, keeping the first occurrence |
| 4 | Region names contain stray spaces and inconsistent capitalization (e.g. `' South'`, `'EAST'`) | 15 | Stripped and converted to title case |
| 5 | Quantity values contain spaces as thousands separators (e.g. `1 762`) | 4 | Removed spaces before numeric conversion |
| 6 | Unit prices use decimal commas (e.g. `39,90`) | 7 | Replaced commas with decimal points |
| 7 | Missing unit prices | 4 | Filled using the known price of the same product |
| 8 | Empty discount values | 959 | Replaced with zero |
| 9 | Negative quantities | 6 | Kept and treated as returns |

After cleaning, 1,500 order lines remain.

## Output

The pipeline generates `revenue_by_region.csv`, containing the total revenue for each region.

The four unusually large quantity values contribute approximately 12.6% of total revenue (324,349 out of 2,570,247). They are significantly higher than the usual quantity range of 1–40 and may represent data entry errors. However, there is insufficient information to classify them as invalid, so they are retained.

These values explain why North has the highest total revenue. Without them, its revenue would be approximately 459,000, lower than South's.

This decision preserves the original data rather than removing potentially valid transactions.
