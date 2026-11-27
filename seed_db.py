from datetime import date

from main import app, db
from model import Category, Product


def seed_database():
    with app.app_context():
        db.create_all()

        category = Category.query.filter_by(
            category_name="Vegetables"
        ).first()

        if category is None:
            category = Category(
                category_name="Vegetables"
            )
            db.session.add(category)
            db.session.flush()

        product = Product.query.filter_by(
            product_name="p2"
        ).first()

        if product is None:
            product = Product(
                product_name="p2",
                price=12.0,
                quantity=1000,
                unit="rs/kg",
                category_id=category.category_id,
                manufacturing_date=date(2026, 1, 1),
                expiring_date=date(2030, 1, 1)
            )
            db.session.add(product)

        db.session.commit()

        print("Database initialized successfully")


if __name__ == "__main__":
    seed_database()