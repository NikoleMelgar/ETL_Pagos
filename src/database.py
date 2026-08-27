import os

from sqlalchemy import create_engine
from dotenv import load_dotenv


# Cargar variables de entorno
load_dotenv()


DATABASE_URL = os.getenv("DATABASE_URL")


if not DATABASE_URL:
    raise ValueError(
        "No se encontró la variable DATABASE_URL"
    )


engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True
)