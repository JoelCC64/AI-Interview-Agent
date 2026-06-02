import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from dotenv import load_dotenv
import logging

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

DATABASE_URL = os.getenv("DB_CONNECTION_STRING")
if not DATABASE_URL:
    raise ValueError(" Database connection string not found.")

# Ensure no DATABASE_URL exists in environment for Chainlit
for key in ["DATABASE_URL", "SQLALCHEMY_DATABASE_URL", "CHAINLIT_DATABASE_URL"]:
    if key in os.environ:
        del os.environ[key]

try:
    engine = create_engine(
        DATABASE_URL, 
        echo=True, 
        pool_pre_ping=True,
        pool_recycle=300
    )
    
    with engine.connect() as connection:
        logger.info("Successfully connected to the database.")
        
except Exception as e:
    logger.error(f"Error Database connection: {e}")
    raise

Base = declarative_base()
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
