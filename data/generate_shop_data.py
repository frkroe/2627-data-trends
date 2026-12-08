"""Generate the NovaShop class dataset.

NovaShop is a fictional online shop based in Spain. The data is used in every
day of the course: ingested on Day 1, cleaned on Day 2, modelled on Day 3 and
searched semantically on Day 4.

The data is deterministic (same seed -> same files) and deliberately a bit
dirty, so there is something to clean:

* duplicated customers and orders
* missing cities and order statuses
* emails with upper case letters and extra spaces
* category names with inconsistent spelling
* orders pointing to customers that do not exist
* order items pointing to products that do not exist
* order items with zero or negative quantity
* failed payments that were retried

Only the Python standard library is used, so the script runs anywhere
(laptop, Docker container or Google Colab).

Usage:
    python generate_shop_data.py                  # scale 1 -> data/shop/
    python generate_shop_data.py --scale 20       # ~400k orders, for benchmarks
    python generate_shop_data.py --out /tmp/shop  # other output folder
"""

import argparse
import csv
import json
import random
from datetime import datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
SEED_DIR = HERE / "seed"

CUSTOMERS_PER_SCALE = 2_000
ORDERS_PER_SCALE = 20_000

FIRST_NAMES = [
    "Lucía", "Sofía", "Martina", "María", "Julia", "Paula", "Valeria", "Emma",
    "Daniela", "Carla", "Alba", "Noa", "Laura", "Elena", "Carmen", "Ana",
    "Hugo", "Martín", "Lucas", "Mateo", "Leo", "Daniel", "Alejandro", "Pablo",
    "Manuel", "Álvaro", "Adrián", "David", "Mario", "Diego", "Javier", "Sergio",
]
LAST_NAMES = [
    "García", "Rodríguez", "González", "Fernández", "López", "Martínez",
    "Sánchez", "Pérez", "Gómez", "Martín", "Jiménez", "Ruiz", "Hernández",
    "Díaz", "Moreno", "Muñoz", "Álvarez", "Romero", "Alonso", "Gutiérrez",
    "Navarro", "Torres", "Domínguez", "Vázquez", "Ramos", "Gil", "Ramírez",
    "Serrano", "Blanco", "Molina", "Morales", "Ortega",
]
EMAIL_DOMAINS = ["gmail.com", "hotmail.com", "yahoo.es", "outlook.com", "upv.es"]
# (city, weight): bigger cities get more customers
CITIES = [
    ("Madrid", 20), ("Barcelona", 16), ("Valencia", 14), ("Sevilla", 8),
    ("Zaragoza", 6), ("Málaga", 6), ("Bilbao", 5), ("Alicante", 5),
    ("Murcia", 4), ("Palma", 4), ("Valladolid", 3), ("Granada", 3),
    ("Castellón", 3), ("A Coruña", 3),
]
ORDER_STATUSES = [
    ("completed", 70), ("shipped", 10), ("placed", 5),
    ("returned", 8), ("cancelled", 7),
]
CHANNELS = [("web", 55), ("app", 35), ("marketplace", 10)]
PAYMENT_METHODS = [("card", 55), ("paypal", 20), ("bizum", 15), ("bank_transfer", 10)]
CARD_BRANDS = ["visa", "mastercard", "amex"]

START_DATE = datetime(2025, 1, 1)
END_DATE = datetime(2026, 11, 30)


def weighted(rng, pairs):
    values, weights = zip(*pairs)
    return rng.choices(values, weights=weights, k=1)[0]


def random_datetime(rng, start, end):
    seconds = int((end - start).total_seconds())
    return start + timedelta(seconds=rng.randint(0, seconds))


def order_datetime(rng):
    """Random order date with more sales in November and December."""
    while True:
        dt = random_datetime(rng, START_DATE, END_DATE)
        boost = 2.0 if dt.month in (11, 12) else 1.0
        if rng.random() < boost / 2.0:
            return dt


def fmt(dt):
    return dt.strftime("%Y-%m-%d %H:%M:%S")


def load_seed():
    products = json.loads((SEED_DIR / "products_catalog.json").read_text(encoding="utf-8"))
    reviews = json.loads((SEED_DIR / "review_texts.json").read_text(encoding="utf-8"))
    return products, reviews


def make_customers(rng, n):
    rows = []
    for i in range(1, n + 1):
        first = rng.choice(FIRST_NAMES)
        last = rng.choice(LAST_NAMES)
        email = f"{first}.{last}{i}@{rng.choice(EMAIL_DOMAINS)}".lower()
        email = (email.replace("á", "a").replace("é", "e").replace("í", "i")
                      .replace("ó", "o").replace("ú", "u").replace("ñ", "n"))
        if rng.random() < 0.03:  # dirty: upper case and extra spaces
            email = f"  {email.upper()} "
        city = weighted(rng, CITIES)
        if rng.random() < 0.02:  # dirty: missing city
            city = ""
        rows.append({
            "customer_id": f"C{i:06d}",
            "first_name": first,
            "last_name": last,
            "email": email,
            "city": city,
            "signup_date": random_datetime(rng, datetime(2023, 1, 1), datetime(2026, 6, 30)).strftime("%Y-%m-%d"),
            "is_active": "true" if rng.random() < 0.9 else "false",
        })
    duplicates = [dict(r) for r in rng.sample(rows, k=max(1, n // 100))]  # dirty: ~1% duplicates
    rows.extend(duplicates)
    rng.shuffle(rows)
    return rows


def make_products(rng, catalog):
    rows = []
    for p in catalog:
        category = p["category"]
        if p["product_id"] in ("P005", "P021"):  # dirty: inconsistent category spelling
            category = category.lower() + " "
        rows.append({
            "product_id": p["product_id"],
            "product_name": p["name"],
            "category": category,
            "brand": p["brand"],
            "price_eur": f"{p['price_eur']:.2f}",
            "description": p["description"],
            "is_discontinued": "true" if p["product_id"] in ("P012", "P034") else "false",
        })
    return rows


def make_orders_and_items(rng, n_orders, customer_ids, catalog):
    product_ids = [p["product_id"] for p in catalog]
    prices = {p["product_id"]: p["price_eur"] for p in catalog}
    # Some products are more popular than others (up to 4x)
    popularity = [rng.uniform(1, 4) for _ in product_ids]

    orders, items = [], []
    for i in range(1, n_orders + 1):
        order_id = f"O{i:07d}"
        customer_id = rng.choice(customer_ids)
        if rng.random() < 0.005:  # dirty: unknown customer
            customer_id = f"C{rng.randint(900_000, 999_999):06d}"
        status = weighted(rng, ORDER_STATUSES)
        if rng.random() < 0.01:  # dirty: missing status
            status = ""
        orders.append({
            "order_id": order_id,
            "customer_id": customer_id,
            "order_date": fmt(order_datetime(rng)),
            "status": status,
            "channel": weighted(rng, CHANNELS),
        })

        n_lines = rng.choices([1, 2, 3, 4], weights=[50, 30, 15, 5], k=1)[0]
        chosen = rng.choices(product_ids, weights=popularity, k=n_lines)
        for line, product_id in enumerate(dict.fromkeys(chosen), start=1):
            quantity = rng.choices([1, 2, 3], weights=[75, 20, 5], k=1)[0]
            if rng.random() < 0.003:  # dirty: impossible quantity
                quantity = rng.choice([0, -1])
            unit_price = prices[product_id]
            if rng.random() < 0.10:  # discount
                unit_price = round(unit_price * rng.choice([0.9, 0.8, 0.7]), 2)
            if rng.random() < 0.003:  # dirty: unknown product
                product_id = "P999"
            items.append({
                "order_id": order_id,
                "line_number": line,
                "product_id": product_id,
                "quantity": quantity,
                "unit_price_eur": f"{unit_price:.2f}",
            })

    duplicates = [dict(o) for o in rng.sample(orders, k=max(1, n_orders // 200))]  # dirty: ~0.5% duplicates
    orders.extend(duplicates)
    orders.sort(key=lambda o: o["order_id"])
    return orders, items


def make_payments(rng, orders, items):
    totals = {}
    for it in items:
        totals[it["order_id"]] = totals.get(it["order_id"], 0.0) + max(it["quantity"], 0) * float(it["unit_price_eur"])

    payments, seen = [], set()
    pid = 0
    for o in orders:
        if o["order_id"] in seen or o["status"] == "cancelled":
            continue
        seen.add(o["order_id"])
        amount_cents = round(totals.get(o["order_id"], 0.0) * 100)
        paid_at = datetime.strptime(o["order_date"], "%Y-%m-%d %H:%M:%S") + timedelta(minutes=rng.randint(0, 30))
        method = weighted(rng, PAYMENT_METHODS)

        def payment(amount, status, method=method, when=paid_at):
            nonlocal pid
            pid += 1
            return {
                "payment_id": f"PAY{pid:07d}",
                "order_id": o["order_id"],
                "method": method,
                "amount_cents": amount,
                "status": status,
                "created_at": fmt(when),
                "details": {
                    "currency": "EUR",
                    "card_brand": rng.choice(CARD_BRANDS) if method == "card" else None,
                    "installments": rng.choice([1, 1, 1, 3, 6]) if method == "card" else 1,
                },
            }

        if rng.random() < 0.03:  # failed first attempt, then success
            payments.append(payment(amount_cents, "failed"))
            payments.append(payment(amount_cents, "success", when=paid_at + timedelta(minutes=5)))
        elif rng.random() < 0.05 and amount_cents > 2000:  # split: gift card + rest
            gift = 1000
            payments.append(payment(gift, "success", method="gift_card"))
            payments.append(payment(amount_cents - gift, "success"))
        else:
            payments.append(payment(amount_cents, "success"))
    return payments


def make_reviews(rng, orders, items, catalog, texts, customers_by_id):
    by_product = {p["product_id"]: p for p in catalog}
    orders_by_id = {o["order_id"]: o for o in orders}
    extra = texts["_extra_sentences"]

    reviews, rid = [], 0
    for it in items:
        order = orders_by_id[it["order_id"]]
        product = by_product.get(it["product_id"])
        if product is None or order["status"] not in ("completed", "returned"):
            continue
        if rng.random() > 0.08:
            continue
        pool = texts[product["category"]] + texts["Any"]
        if order["status"] == "returned":  # returned orders get bad reviews
            pool = [t for t in pool if t[0] <= 2]
        rating, title, text = rng.choice(pool)
        text = text.format(name=product["name"])
        if rng.random() < 0.4:
            city = customers_by_id.get(order["customer_id"], {}).get("city") or "Valencia"
            text = f"{text} {rng.choice(extra).format(city=city)}"
        rid += 1
        created = datetime.strptime(order["order_date"], "%Y-%m-%d %H:%M:%S") + timedelta(days=rng.randint(3, 20))
        reviews.append({
            "review_id": f"R{rid:06d}",
            "order_id": order["order_id"],
            "product_id": product["product_id"],
            "customer_id": order["customer_id"],
            "rating": rating,
            "title": title,
            "text": text,
            "created_at": fmt(created),
            "metadata": {
                "verified_purchase": True,
                "device": rng.choice(["web", "app"]),
                "helpful_votes": rng.choices([0, 1, 2, 5, 12], weights=[50, 20, 15, 10, 5], k=1)[0],
            },
        })
    return reviews


def write_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def write_jsonl(path, rows):
    with path.open("w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def generate(scale=1, out=HERE / "shop", seed=42):
    rng = random.Random(seed)
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    catalog, texts = load_seed()

    customers = make_customers(rng, CUSTOMERS_PER_SCALE * scale)
    customer_ids = sorted({c["customer_id"] for c in customers})
    customers_by_id = {c["customer_id"]: c for c in customers}
    products = make_products(rng, catalog)
    orders, items = make_orders_and_items(rng, ORDERS_PER_SCALE * scale, customer_ids, catalog)
    payments = make_payments(rng, orders, items)
    reviews = make_reviews(rng, orders, items, catalog, texts, customers_by_id)

    write_csv(out / "customers.csv", customers)
    write_csv(out / "products.csv", products)
    write_csv(out / "orders.csv", orders)
    write_csv(out / "order_items.csv", items)
    write_jsonl(out / "payments.jsonl", payments)
    write_jsonl(out / "reviews.jsonl", reviews)

    counts = {
        "customers.csv": len(customers), "products.csv": len(products),
        "orders.csv": len(orders), "order_items.csv": len(items),
        "payments.jsonl": len(payments), "reviews.jsonl": len(reviews),
    }
    for name, n in counts.items():
        print(f"{name:<16} {n:>9,} rows")
    print(f"Written to {out}")
    return counts


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--scale", type=int, default=1, help="1 = 20k orders (default), 20 = 400k orders")
    parser.add_argument("--out", default=str(HERE / "shop"), help="output folder (default: data/shop)")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    generate(args.scale, args.out, args.seed)
