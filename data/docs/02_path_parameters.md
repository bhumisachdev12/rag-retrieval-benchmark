# Path Parameters

You can declare path "parameters" or "variables" with the same syntax used by Python format strings:

```python
from fastapi import FastAPI

app = FastAPI()


@app.get("/items/{item_id}")
async def read_item(item_id: int):
    return {"item_id": item_id}
```

The value of the path parameter `item_id` will be passed to your function as the argument `item_id`.

## Data conversion and validation

Because you declared `item_id: int`, if you run this and open the browser at `/items/3`, you will see a response of `{"item_id":3}`. FastAPI gives you editor support because the type is checked, and if you send `/items/foo`, you will see a nice HTTP error, because `foo` is not a valid `int`. The same error would appear if you provided a `float` instead of an `int`.

This is thanks to Pydantic, which does all the data validation under the hood, so you get all the benefits from it, and you know it is well applied.

## Order matters

When creating path operations, you can find situations where you have a fixed path, like `/users/me`, and also a path with a parameter `/users/{user_id}`. Because path operations are evaluated in order, you need to make sure that the path for `/users/me` is declared before the one for `/users/{user_id}`:

```python
@app.get("/users/me")
async def read_user_me():
    return {"user_id": "the current user"}


@app.get("/users/{user_id}")
async def read_user(user_id: str):
    return {"user_id": user_id}
```

Otherwise, the path for `/users/{user_id}` would match also for `/users/me`, "thinking" that it's receiving a parameter `user_id` with a value of `"me"`.

## Predefined values

If you want the path parameter to be a predefined set of values, you can use a standard Python `Enum`:

```python
from enum import Enum


class ModelName(str, Enum):
    alexnet = "alexnet"
    resnet = "resnet"
    lenet = "lenet"


@app.get("/models/{model_name}")
async def get_model(model_name: ModelName):
    if model_name is ModelName.alexnet:
        return {"model_name": model_name, "message": "Deep Learning FTW!"}
    return {"model_name": model_name, "message": "Have some residuals"}
```

## Path parameters containing paths

Using an option directly from Starlette you can declare a path parameter containing a path using a URL like `/files/{file_path:path}`. In this case, the name of the parameter is `file_path`, and the last part, `:path`, tells it that the parameter should match any path, so you can use it with a parameter that can contain `/some/other/path`.
