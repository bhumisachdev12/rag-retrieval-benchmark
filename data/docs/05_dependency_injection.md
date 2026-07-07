# Dependency Injection

FastAPI has a very powerful but intuitive Dependency Injection system. It is designed to be very simple to use, and to make it very easy for any developer to integrate other components with FastAPI.

## What is "Dependency Injection"

In programming, "Dependency Injection" means that there is a way for your code (in this case, your path operation functions) to declare things that it requires to work and use: "dependencies". And then, that system (in this case FastAPI) will take care of doing whatever is needed to provide your code with those needed dependencies ("inject" the dependencies).

This is very useful when you need to:

- Have shared logic (the same code logic again and again).
- Share database connections.
- Enforce security, authentication, role requirements, etc.
- And many other things.

## First Steps

Let's see a very simple example. It will be so simple that it is not very useful, for now. But this way we can focus on how the Dependency Injection system works.

```python
from typing import Union

from fastapi import Depends, FastAPI

app = FastAPI()


async def common_parameters(q: Union[str, None] = None, skip: int = 0, limit: int = 100):
    return {"q": q, "skip": skip, "limit": limit}


@app.get("/items/")
async def read_items(commons: dict = Depends(common_parameters)):
    return commons


@app.get("/users/")
async def read_users(commons: dict = Depends(common_parameters)):
    return commons
```

## Classes as Dependencies

You noticed that to create a dependency you just need a "callable". A "callable" in Python is anything that Python can "call" like a function. This means that you can use classes as dependencies, not just functions, since classes are also callable.

## Sub-dependencies

FastAPI supports creating dependencies that have "sub-dependencies", of any depth. FastAPI will take care of solving them.

## Dependencies in path operation decorators

In some cases you don't really need the return value of a dependency inside your path operation function, or the dependency doesn't return a value, but you still need it to be executed/solved. For those cases, instead of declaring a path operation function parameter with `Depends`, you can add a `list` of `dependencies` to the path operation decorator:

```python
@app.get("/items/", dependencies=[Depends(verify_token), Depends(verify_key)])
async def read_items():
    return [{"item": "Foo"}, {"item": "Bar"}]
```

## Global Dependencies

For some types of applications you might want to add dependencies to the whole application. Similar to the way you can add `dependencies` to the path operation decorators, you can add them to the `FastAPI` application by passing a `dependencies` parameter when creating it, and they will be applied to all the path operations in the application.
