from sqlalchemy import Column, Integer, String, Boolean
from database import Base



# Librarian table -- represents the staff members who can register/log in
# and manage the library's book records. This is the table we authenticate
# against for JWT login.
class Librarian(Base):
    __tablename__ = "librarians"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    email = Column(String, unique=True, index=True)

    # IMPORTANT: this column stores the HASHED password (e.g. $2b$12$...),
    # never the plain-text password the user typed in.
    password = Column(String)



# Book table -- represents each book title available in the library.
class Book(Base):
    __tablename__ = "books"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    author = Column(String, index=True)
    isbn = Column(String, unique=True, index=True)

    # total_copies = how many copies the library owns in total
    # available_copies = how many are currently free to be issued
    total_copies = Column(Integer, default=1)
    available_copies = Column(Integer, default=1)

    # is_available is a quick flag we can filter on, kept in sync whenever
    # available_copies changes (see main.py CRUD logic).
    is_available = Column(Boolean, default=True)
