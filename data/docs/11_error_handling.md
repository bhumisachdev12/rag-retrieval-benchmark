# Handling Errors

There are many situations in which you need to notify an error to a client that is using your API. This client could be a browser with a frontend, code from someone else, an IoT device, etc.

## Use HTTPException

To return HTTP responses with errors to the client you use `HTTPException`.

```python
from fastapi import FastAPI, HTTPException

app = FastAPI()

items = {"foo": "The Foo Wrestlers"}


@app.get("/items/{item_id}")
async def read_item(item_id: str):
    if item_id not in items:
        raise HTTPException(status_code=404, detail="Item not found")
    return {"item": items[item_id]}
```

`HTTPException` is a normal Python exception with additional data relevant for APIs. Because it's a Python exception, you don't `return` it, you `raise` it.

## Add custom headers

There are some situations in which it's useful to be able to add custom headers to the HTTP error, for example for some types of security. You can add custom headers by passing a `headers` parameter:

```python
raise HTTPException(status_code=404, detail="Item not found", headers={"X-Error": "There goes my error"})
```

## Install custom exception handlers

You can add custom exception handlers with the same exception utilities from Starlette. Let's say you have a custom exception `UnicornException` that you (or a library you use) might raise.

```python
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse


class UnicornException(Exception):
    def __init__(self, name: str):
        self.name = name


app = FastAPI()


@app.exception_handler(UnicornException)
async def unicorn_exception_handler(request: Request, exc: UnicornException):
    return JSONResponse(
        status_code=418,
        content={"message": f"Oops! {exc.name} did something. There goes a rainbow..."},
    )
```

## Override the default exception handlers

FastAPI has some default exception handlers. These handlers are in charge of returning the default JSON responses when you `raise` an `HTTPException` and when the request has invalid data. You can override these exception handlers with your own.

## Override the HTTP exception handler

```python
from fastapi.exceptions import RequestValidationError
from fastapi.responses import PlainTextResponse


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc):
    return PlainTextResponse(str(exc), status_code=400)
```

## Re-use FastAPI's exception handlers

If you want to use the exception along with the same default exception handlers from FastAPI, you can import and reuse the default exception handlers from `fastapi.exception_handlers`.
