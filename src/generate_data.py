"""Generate synthetic dealer, customer and sales data for the pipeline."""
import random
from pathlib import Path

import pandas as pd
from faker import Faker

fake = Faker("en_US")
Faker.seed(42)
random.seed(42)

OUT_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"
OUT_DIR.mkdir(parents=True, exist_ok=True)

NUM_DEALERS = 50
NUM_CUSTOMERS = 2000
NUM_SALES = 20000

MODELS = {
    "Camry": 28000, "Corolla": 22000, "RAV4": 31000, "Highlander": 40000,
    "Tacoma": 33000, "Tundra": 45000, "Prius": 29000, "Sienna": 39000,
}
REGIONS = ["Northeast", "Southeast", "Midwest", "Southwest", "West"]
PAYMENT_TYPES = ["Cash", "Finance", "Lease"]


def make_dealers():
    rows = []
    for i in range(1, NUM_DEALERS + 1):
        rows.append({
            "dealer_id": f"D{i:03d}",
            "dealer_name": f"{fake.last_name()} Motors",
            "city": fake.city(),
            "state": fake.state_abbr(),
            "region": random.choice(REGIONS),
            "opened_date": fake.date_between(start_date="-20y", end_date="-1y"),
        })
    return pd.DataFrame(rows)


def make_customers():
    rows = []
    for i in range(1, NUM_CUSTOMERS + 1):
        rows.append({
            "customer_id": f"C{i:05d}",
            "first_name": fake.first_name(),
            "last_name": fake.last_name(),
            "email": fake.email(),
            "phone": fake.phone_number(),
            "city": fake.city(),
            "state": fake.state_abbr(),
            "signup_date": fake.date_between(start_date="-5y", end_date="today"),
        })
    return pd.DataFrame(rows)


def make_sales():
    rows = []
    for i in range(1, NUM_SALES + 1):
        model = random.choice(list(MODELS))
        price = round(MODELS[model] * random.uniform(0.9, 1.15), 2)
        rows.append({
            "sale_id": f"S{i:06d}",
            "dealer_id": f"D{random.randint(1, NUM_DEALERS):03d}",
            "customer_id": f"C{random.randint(1, NUM_CUSTOMERS):05d}",
            "sale_date": fake.date_between(start_date="-2y", end_date="today"),
            "model": model,
            "model_year": random.choice([2024, 2025, 2026]),
            "price": price,
            "payment_type": random.choice(PAYMENT_TYPES),
            "salesperson": fake.name(),
        })
    df = pd.DataFrame(rows)

    # Add some dirty data on purpose so the silver layer has real cleaning to do
    dupes = df.sample(frac=0.01, random_state=1)              # 1% duplicate rows
    df = pd.concat([df, dupes], ignore_index=True)
    null_idx = df.sample(frac=0.01, random_state=2).index     # 1% missing customer_id
    df.loc[null_idx, "customer_id"] = None
    neg_idx = df.sample(frac=0.005, random_state=3).index     # 0.5% negative prices
    df.loc[neg_idx, "price"] = -df.loc[neg_idx, "price"]
    return df


def main():
    datasets = {
        "dealers": make_dealers(),
        "customers": make_customers(),
        "sales": make_sales(),
    }
    for name, df in datasets.items():
        path = OUT_DIR / f"{name}.csv"
        df.to_csv(path, index=False)
        print(f"{name}: {len(df)} rows -> {path}")


if __name__ == "__main__":
    main()