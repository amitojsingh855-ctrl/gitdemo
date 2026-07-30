from datetime import datetime, timedelta

from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from jose import jwt, JWTError
from passlib.context import CryptContext

from database import engine, get_db
from model import Base, Librarian, Book
from schema import (
    LibrarianSchema,
    LoginSchema,
    TokenSchema,
    BookCreateSchema,
    BookUpdateSchema,
    BookResponseSchema,
)

app = FastAPI(title="Library Book Management System")

# Creates all tables defined in model.py if they don't already exist.
Base.metadata.create_all(bind=engine)



# JWT CONFIGURATION

# SECRET_KEY is used to sign and verify JWT tokens.
# In a real project, never hardcode this -- load it from an environment
# variable (e.g. using python-dotenv) so it isn't committed to source control.
SECRET_KEY = "library_super_secret_key"

# ALGORITHM is the signing method used to encrypt/sign the token.
ALGORITHM = "HS256"

# How long a token stays valid before the user must log in again.
ACCESS_TOKEN_EXPIRE_MINUTES = 60

# OAuth2PasswordBearer tells FastAPI to look for a token in the
# "Authorization: Bearer <token>" header, and also powers the little
# "Authorize" button in the /docs Swagger UI.
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")


def create_token(data: dict) -> str:
    """
    Creates a signed JWT token containing the given payload data, plus an
    expiry time ("exp" claim). jose automatically rejects expired tokens
    when we later try to decode them.
    """
    payload = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    payload.update({"exp": expire})

    token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
    return token


def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> Librarian:
    """
    This dependency is attached to every PROTECTED endpoint.

    1. FastAPI extracts the token from the Authorization header (via
       oauth2_scheme) and passes it in here.
    2. We decode and verify the token's signature and expiry.
    3. We look up the librarian named in the token's payload.
    4. If any step fails, we raise 401 Unauthorized -- the endpoint code
       never even runs.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("username")
        if username is None:
            raise credentials_exception
    except JWTError:
        # Covers both an invalid signature and an expired token.
        raise credentials_exception

    user = db.query(Librarian).filter(Librarian.username == username).first()
    if user is None:
        raise credentials_exception

    return user


# SECTION 2: PASSWORD HASHING

# CryptContext configures HOW passwords are hashed. We use bcrypt, a slow
# and salted hashing algorithm designed specifically for passwords.
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    """Turns a plain-text password into a secure bcrypt hash before saving it."""
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Checks a plain-text password against a stored hash.
    We can't do plain_password == hashed_password directly, because the
    same password produces a different-looking hash every time it's hashed
    (bcrypt adds a random salt) -- so we let bcrypt do the comparison.
    """
    return pwd_context.verify(plain_password, hashed_password)



# SECTION 3: AUTH ENDPOINTS (Register / Login)

@app.post("/register", status_code=status.HTTP_201_CREATED)
def register_librarian(librarian: LibrarianSchema, db: Session = Depends(get_db)):
    """Creates a new librarian account with a securely hashed password."""

    existing_user = db.query(Librarian).filter(
        Librarian.username == librarian.username
    ).first()

    if existing_user:
        raise HTTPException(status_code=400, detail="Username already exists")

    new_librarian = Librarian(
        username=librarian.username,
        email=librarian.email,
        password=hash_password(librarian.password),  # never store plain text
    )

    db.add(new_librarian)
    db.commit()
    db.refresh(new_librarian)

    return {"message": "Librarian registered successfully", "username": new_librarian.username}


@app.post("/login", response_model=TokenSchema)
def login_librarian(credentials: LoginSchema, db: Session = Depends(get_db)):
    """Verifies username/password and returns a JWT access token."""

    user = db.query(Librarian).filter(Librarian.username == credentials.username).first()

    if user is None:
        raise HTTPException(status_code=404, detail="User not found")

    if not verify_password(credentials.password, user.password):
        raise HTTPException(status_code=401, detail="Incorrect password")

    token = create_token({"username": user.username})

    return {"access_token": token, "token_type": "bearer"}


# SECTION 4: BOOK CRUD ENDPOINTS  (all protected by get_current_user)

@app.post("/books", response_model=BookResponseSchema, status_code=status.HTTP_201_CREATED)
def create_book(
    book: BookCreateSchema,
    db: Session = Depends(get_db),
    current_user: Librarian = Depends(get_current_user),  # must be logged in
):
    """CREATE: adds a new book to the library."""

    existing_book = db.query(Book).filter(Book.isbn == book.isbn).first()
    if existing_book:
        raise HTTPException(status_code=400, detail="A book with this ISBN already exists")

    new_book = Book(
        title=book.title,
        author=book.author,
        isbn=book.isbn,
        total_copies=book.total_copies,
        available_copies=book.total_copies,  # all copies start out available
        is_available=book.total_copies > 0,
    )

    db.add(new_book)
    db.commit()
    db.refresh(new_book)  # loads the auto-generated id back onto new_book

    return new_book


@app.get("/books", response_model=list[BookResponseSchema])
def get_all_books(
    db: Session = Depends(get_db),
    current_user: Librarian = Depends(get_current_user),
):
    """READ (many): returns every book in the library."""
    return db.query(Book).all()


@app.get("/books/{book_id}", response_model=BookResponseSchema)
def get_book(
    book_id: int,
    db: Session = Depends(get_db),
    current_user: Librarian = Depends(get_current_user),
):
    """READ (one): returns a single book by its id."""

    book = db.query(Book).filter(Book.id == book_id).first()
    if book is None:
        raise HTTPException(status_code=404, detail="Book not found")

    return book