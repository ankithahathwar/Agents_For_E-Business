"""Seeds the 675-item curated catalog from products.json into PostgreSQL."""
import json
import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")


def seed_products():
    with open(os.path.join(os.path.dirname(__file__), "products.json"), "r", encoding="utf-8") as f:
        products = json.load(f)

    conn = psycopg2.connect(DATABASE_URL)
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS products (
            base_product_id VARCHAR(100) PRIMARY KEY,
            name VARCHAR(255) NOT NULL,
            category VARCHAR(100) NOT NULL,
            description TEXT,
            customization_matrix JSONB,
            image_url TEXT
        );
    """)

    for p in products:
        cur.execute(
            """
            INSERT INTO products (base_product_id, name, category, description, customization_matrix, image_url)
            VALUES (%s, %s, %s, %s, %s::jsonb, %s)
            ON CONFLICT (base_product_id) DO UPDATE SET
                name = EXCLUDED.name,
                category = EXCLUDED.category,
                description = EXCLUDED.description,
                customization_matrix = EXCLUDED.customization_matrix,
                image_url = EXCLUDED.image_url;
            """,
            (
                p["base_product_id"],
                p["name"],
                p["category"],
                p["description"],
                json.dumps(p["customization_matrix"]),
                p.get("image_url"),
            ),
        )

    conn.commit()
    cur.close()
    conn.close()
    print(f"Seeded {len(products)} products into PostgreSQL.")


if __name__ == "__main__":
    seed_products()
