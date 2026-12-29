from app.auth import hash_password
from app.database import SessionLocal
from app.models import Category, Product, User

CATEGORIES = ["Guitars", "Vinyl Records", "Synthesizers"]

# title, artist or brand, price, stock, category, release year
PRODUCTS = [
    ("Stratocaster", "Fender", "799.99", 5, "Guitars", 1954),
    ("Les Paul Standard", "Gibson", "2499.00", 2, "Guitars", 1952),
    ("Abbey Road", "The Beatles", "29.99", 20, "Vinyl Records", 1969),
    ("Kind of Blue", "Miles Davis", "27.50", 1, "Vinyl Records", 1959),
    ("Minimoog Model D", "Moog", "4999.00", 1, "Synthesizers", 1970),
    ("Juno-106", "Roland", "1599.00", 0, "Synthesizers", 1984),
]

# username, password, role (for local testing only)
USERS = [
    ("admin", "admin123", "admin"),
    ("customer", "customer123", "customer"),
]


def seed():
    with SessionLocal() as db:
        for name in CATEGORIES:
            if not db.query(Category).filter(Category.name == name).first():
                db.add(Category(name=name))
        db.commit()

        for title, brand, price, stock, category_name, year in PRODUCTS:
            if not db.query(Product).filter(Product.title == title).first():
                category = (
                    db.query(Category).filter(Category.name == category_name).one()
                )
                db.add(
                    Product(
                        title=title,
                        artist_or_brand=brand,
                        price=price,
                        stock=stock,
                        category_id=category.id,
                        release_year=year,
                    )
                )

        for username, password, role in USERS:
            if not db.query(User).filter(User.username == username).first():
                db.add(
                    User(
                        username=username,
                        hashed_password=hash_password(password),
                        role=role,
                    )
                )
        db.commit()
    print("Database seeded")


if __name__ == "__main__":
    seed()