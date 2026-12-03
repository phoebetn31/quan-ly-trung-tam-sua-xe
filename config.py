import os
from dotenv import load_dotenv
from sqlalchemy.engine import URL

load_dotenv() #doc thong tin trong env

#lay thong tin tu DB
class Config:
    SECRET_KEY = os.getenv("SECRET_KEY")

    SQLALCHEMY_DATABASE_URI = URL.create(
        drivername="mysql+pymysql",
        username=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT", 3306)),
        database=os.getenv("DB_NAME"),
        query={"charset": "utf8"},
    )

    SQLALCHEMY_TRACK_MODIFICATIONS = False

