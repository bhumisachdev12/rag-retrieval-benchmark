# Query Parameters

When you declare other function parameters that are not part of the path parameters, they are automatically interpreted as "query" parameters:

```python
from fastapi import FastAPI

app = FastAPI()

fake_items_db = [{"item_name": "Foo"}, {"item_name": "Bar"}, {"item_name": "Baz"}]


@app.get("/items/")
async def read_item(skip: int = 0, limit: int = 10):
    return fake_items_db[skip : skip + limit]
```

The query is the set of key-value pairs that go after the `?` in a URL, separated by `&` characters. For example, in the URL `http://127.0.0.1:8000/items/?skip=0&limit=10`, the query parameters are `skip` with a value of `0` and `limit` with a value of `10`.

## Defaults

As query parameters are not a fixed part of a path, they can be optional and can have default values. In the example above, `skip=0` and `limit=10` are the defaults.

## Optional parameters

You can declare optional query parameters by setting their default to `None`:

```python
from typing import Union


@app.get("/items/{item_id}")
async def read_item(item_id: str, q: Union[str, None] = None):
    if q:
        return {"item_id": item_id, "q": q}
    return {"item_id": item_id}
```

## Query parameter type conversion

You can also declare `bool` types, and they will be converted. So, if your path operation has a parameter declared as `bool`, values like `1`, `True`, `true`, `on`, `yes` will all be interpreted as `True`; values like `0`, `False`, `false`, `off`, `no` will be `False`.

## Multiple path and query parameters

You can declare multiple path parameters and query parameters at the same time; FastAPI knows which is which because it matches the parameter names to the path parameter names in the path.

## Required query parameters

When you want to make a query parameter required, you just don't declare any default value:

```python
@app.get("/items/{item_id}")
async def read_user_item(item_id: str, needy: str):
    item = {"item_id": item_id, "needy": needy}
    return item
```

Here the query parameter `needy` is a required query parameter of type `str`. If you open in your browser a URL that does not include the required parameter, you will see an error like a `422` "Unprocessable Entity" indicating the field is required.
