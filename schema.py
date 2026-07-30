from pydantic import BaseModel, EmailStr
from typing import Optional



# Used when a new librarian registers an account.
class LibrarianSchema(BaseModel):
    username: str
    email: EmailStr
    password: str



# Used when a librarian logs in.
class LoginSchema(BaseModel):
    username: str
    password: str



# Returned after a successful login -- contains the JWT access token that
# the client must send back on future requests (in the Authorization header).
class TokenSchema(BaseModel):
    access_token: str
    token_type: str = "bearer"



# Used when creating a new book (input for the "Create" in CRUD).
class BookCreateSchema(BaseModel):
    title: str
    author: str
    isbn: str
    total_copies: int = 1



# Used when updating an existing book (input for the "Update" in CRUD).
# Every field is Optional because the client may only want to change one
# or two fields, not send the whole object again.
class BookUpdateSchema(BaseModel):
    title: Optional[str] = None
    author: Optional[str] = None
    isbn: Optional[str] = None
    total_copies: Optional[int] = None
    available_copies: Optional[int] = None



# Used to send book data back to the client (output for "Read" in CRUD).
#
# model_config = {"from_attributes": True} tells Pydantic it's allowed to
# read data directly from a SQLAlchemy model object (e.g. book.title)
# instead of only from a dictionary. (This setting was called "orm_mode"
# in Pydantic v1 -- "from_attributes" is the current Pydantic v2 name.)
class BookResponseSchema(BaseModel):
    id: int
    title: str
    author: str
    isbn: str
    total_copies: int
    available_copies: int
    is_available: bool

    model_config = {"from_attributes": True}
