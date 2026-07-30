from sqlalchemy import create_engine
#create_engine responsible to create connection between python and database

from sqlalchemy.ext.declarative import declarative_base
#declarative_base helps to create database tables

from sqlalchemy.orm import sessionmaker
# sessionmaker is used to create sessions that helps to perform CRUD operations

DATABASE_URL = "postgresql://postgres:amitojpostgre@localhost/library_db"
#it is a connection string hepls to connect with database

engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(bind = engine)

Base = declarative_base()

# Dependency Injection function

def get_db():

    db = SessionLocal()
    # creates database session
    
    try:
        yield db
        # temporarily gives session to API

    finally:

        db.close()
        # closes session after API closes    