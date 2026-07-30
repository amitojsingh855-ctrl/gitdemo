# Library Book Management System (FastAPI)

A small demo project showing:
- FastAPI project structure (`main`, `database`, `model`, `schema`)
- CRUD operations (Create, Read, Update, Delete) on a `Book` resource
- Password hashing with `passlib` (bcrypt)
- JWT authentication with `python-jose`, including a real token
  verification dependency (`get_current_user`) protecting the CRUD routes

## Project structure

```
library_management_system/
├── database.py   # engine, session, Base, get_db dependency
├── model.py      # Librarian + Book SQLAlchemy tables
├── schema.py     # Pydantic request/response schemas
├── main.py       # app, auth logic, and all API endpoints
├── requirements.txt
└── README.md
```

## Setup

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload
```

The API will be live at `http://127.0.0.1:8000`, with interactive docs at
`http://127.0.0.1:8000/docs`.

By default this project uses **SQLite** (`library.db`, created automatically
on first run) so students can run it immediately with no extra setup. To use
PostgreSQL instead, change `DATABASE_URL` in `database.py`.

## Endpoints

| Method | Path              | Auth required | Description                       |
|--------|-------------------|:-------------:|------------------------------------|
| POST   | `/register`       | No            | Register a new librarian account   |
| POST   | `/login`          | No            | Log in, get back a JWT access token|
| POST   | `/books`          | Yes           | Create a new book                  |
| GET    | `/books`          | Yes           | List all books                     |
| GET    | `/books/{book_id}`| Yes           | Get one book by id                 |
| PUT    | `/books/{book_id}`| Yes           | Update a book (partial updates ok) |
| DELETE | `/books/{book_id}`| Yes           | Delete a book                      |

## Trying it out (typical flow)

1. `POST /register` with `{"username": "alice", "email": "alice@lib.com", "password": "pass123"}`
2. `POST /login` with `{"username": "alice", "password": "pass123"}` → copy the `access_token`
3. In Swagger UI, click **Authorize** and paste the token (or add header
   `Authorization: Bearer <token>` manually), then call any `/books` endpoint.

## Notes for teaching

- `hash_password` / `verify_password` show why you can't compare plain-text
  passwords to hashes directly (bcrypt salts each hash differently).
- `get_current_user` is the piece that's often missing in first-draft JWT
  demos: issuing a token is easy, but you also need a dependency that
  decodes and validates it on every protected route -- that's what actually
  makes the routes "protected."
- `SECRET_KEY` is hardcoded here for simplicity; in a real project, load it
  from a `.env` file via `python-dotenv` instead.
