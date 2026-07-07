# Testing

Thanks to Starlette, testing FastAPI applications is easy and enjoyable. It is based on HTTPX, which in turn is designed based on Requests, so it's very familiar and intuitive.

## Using TestClient

```python
from fastapi import FastAPI
from fastapi.testclient import TestClient

app = FastAPI()


@app.get("/")
async def read_main():
    return {"msg": "Hello World"}


client = TestClient(app)


def test_read_main():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"msg": "Hello World"}
```

Notice that the testing functions are normal `def`, not `async def`. Because you are using the `TestClient` object the same way as you do with `httpx`, calls are synchronous, not `async`, so you can just call `test_client` without any special syntax.

## Separating tests

In a real application, you probably would have your tests in a different file. And your FastAPI application might also be composed of several files/modules. You put your app in one module, and then you have another module `test_main.py` with your tests.

## Extended testing example

You can expand this example to test more complex scenarios, extend the testing to use more advanced features. Let's say that you want to add extra checks and validations to the previous application, extending it a bit.

```python
from fastapi import FastAPI, Header, HTTPException
from fastapi.testclient import TestClient
from pydantic import BaseModel


class Item(BaseModel):
    id: str
    title: str
    description: str | None = None


app = FastAPI()


@app.get("/items/{item_id}", response_model=Item)
async def read_item(item_id: str, x_token: str = Header()):
    if x_token != "coneofsilence":
        raise HTTPException(status_code=400, detail="Invalid X-Token header")
    return {"id": item_id, "title": "Foo"}
```

## Testing WebSockets

You can use the same `TestClient` to test WebSockets. For this, you use the `TestClient` in a `with` statement, connecting to the WebSocket.

## Running Tests

You would normally have a file `test_main.py` with your tests, and you can run all of them with `pytest`:

```
pytest
```
