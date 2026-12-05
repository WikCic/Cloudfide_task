import pandas as pd

from solution import add_virtual_column


def run(src="sales.csv", dst="revenue_by_region.csv"):
    df = pd.read_csv(src, dtype=str, keep_default_na=False)
    df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")

    n = len(df)
    df = df[df["order_id"].str.fullmatch(r"SO-\d+")]
    print("header and TOTAL rows removed:", n - len(df))

    n = len(df)
    df = df.drop_duplicates()
    print("duplicates removed:", n - len(df))

    region = df["region"].str.strip().str.title()
    print("regions fixed:", (region != df["region"]).sum())
    df = df.assign(region=region)

    quantity = df["quantity"].str.replace(" ", "", regex=False)
    print("quantities with spaces:", (quantity != df["quantity"]).sum())
    df = df.assign(quantity=pd.to_numeric(quantity))

    price = df["unit_price"].str.replace(",", ".", regex=False)
    print("prices with comma:", (price != df["unit_price"]).sum())
    price = pd.to_numeric(price.where(price != ""))

    # Check that every product has only one known unit price.
    prices_per_product = price.groupby(df["product"]).nunique()

    if (prices_per_product > 1).any():
        raise ValueError("Some products have multiple different unit prices")

    price_of_product = price.groupby(df["product"]).first()

    print("missing prices filled:", price.isna().sum())

    df = df.assign(unit_price=price.fillna(df["product"].map(price_of_product)))

    if df["unit_price"].isna().any():
        raise ValueError("Some unit prices are missing and cannot be inferred")

    print("empty discounts:", (df["discount"] == "").sum())
    df = df.assign(discount=pd.to_numeric(df["discount"].replace("", "0")))

    print("negative quantities (kept):", (df["quantity"] < 0).sum())

    df = add_virtual_column(df, "quantity * unit_price - discount", "revenue")

    if df.empty:
        raise ValueError("could not compute revenue")

    result = df.groupby("region", as_index=False)["revenue"].sum().round(2)

    result.to_csv(dst, index=False)
    print(result)


if __name__ == "__main__":
    run()
