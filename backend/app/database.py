import os

from dotenv import load_dotenv
from sqlalchemy import URL, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# Read the values from the .env file
load_dotenv()

# Build the MySQL connection address from those values
DATABASE_URL = URL.create(
    drivername="mysql+pymysql",
    username=os.environ["DB_USER"],
    password=os.environ["DB_PASSWORD"],
    host=os.environ["DB_HOST"],
    port=int(os.environ["DB_PORT"]),
    database=os.environ["DB_NAME"],
)

# engine = the connection to MySQL
engine = create_engine(DATABASE_URL, pool_pre_ping=True)

# SessionLocal() = one conversation with the database
SessionLocal = sessionmaker(bind=engine, autoflush=False)

# Every model (table) inherits from Base
Base = declarative_base()


# Gives each API request its own session, and always closes it
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()