# SQL (Relational) Databases

FastAPI doesn't require you to use a SQL (relational) database. But you can use any relational database that you want. Here we'll see an example using SQLModel, built by the same author of FastAPI to nicely integrate SQLAlchemy and Pydantic.

## Create the SQLModel models

```python
from typing import Optional

from sqlmodel import Field, SQLModel


class Hero(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(index=True)
    secret_name: str
    age: Optional[int] = Field(default=None, index=True)
```

## Create an Engine

A SQLModel `engine` (which is actually a SQLAlchemy `engine` underneath) is what holds the connections to the database. You would have one single `engine` object for all your code to connect to the same database.

```python
from sqlmodel import create_engine

sqlite_file_name = "database.db"
sqlite_url = f"sqlite:///{sqlite_file_name}"

engine = create_engine(sqlite_url, echo=True)
```

Setting `echo=True` will make the engine print all the SQL statements it executes, which can help you understand what is happening underneath.

## Create the tables

```python
def create_db_and_tables():
    SQLModel.metadata.create_all(engine)
```

## Create a Session Dependency

A `Session` is what stores the objects in memory and keeps track of any changes needed in the data, then it uses the `engine` to communicate with the database.

```python
from sqlmodel import Session

def get_session():
    with Session(engine) as session:
        yield session
```

## Read Data with Connection Pooling

When using SQLite, avoid multiple threads for the same session. With other databases like PostgreSQL or MySQL, most FastAPI applications will use standard connection pools to manage many concurrent requests efficiently, and `SessionDep` (a `Depends()` annotated dependency) is created once per request, reused for all the database interactions in that request, and then closed automatically afterwards.

## Migrations

Because in this simple example we are creating the tables at application startup, if you needed to add or modify columns in production, you would use a migration tool like Alembic to handle changes to the table schema in a controlled way.
