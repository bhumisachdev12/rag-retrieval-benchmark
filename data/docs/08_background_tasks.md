# Background Tasks

You can define background tasks to be run after returning a response. This is useful for operations that need to happen after a request, but that the client doesn't really have to be waiting for the operation to complete before receiving the response.

This includes, for example:

- Email notifications sent after performing an action.
- Processing data, for example, receiving a file that must go through a slow process, you can return a response of "Accepted" (HTTP 202) and process it in the background.

## Using BackgroundTasks

First, import `BackgroundTasks` and define a parameter in your path operation function with a type declaration of `BackgroundTasks`:

```python
from fastapi import BackgroundTasks, FastAPI

app = FastAPI()


def write_notification(email: str, message=""):
    with open("log.txt", mode="w") as email_file:
        content = f"notification for {email}: {message}"
        email_file.write(content)


@app.post("/send-notification/{email}")
async def send_notification(email: str, background_tasks: BackgroundTasks):
    background_tasks.add_task(write_notification, email, message="some notification")
    return {"message": "Notification sent in the background"}
```

FastAPI knows to create an object of type `BackgroundTasks` and pass it as that parameter automatically.

## Adding multiple background tasks

You can add multiple background tasks by calling `add_task()` multiple times, and they will run sequentially in the order they were added.

## Dependency Injection with Background Tasks

`BackgroundTasks` also works with the dependency injection system. You can declare a parameter of type `BackgroundTasks` at multiple levels: in a path operation function, in a dependency, in a sub-dependency, etc. FastAPI knows how to handle each case correctly.

## Caveats

If you need to perform heavy background computation and don't necessarily need it to be run by the same process, you might benefit from using other bigger tools like Celery. They tend to require more complex configurations, a message/job queue manager, like RabbitMQ or Redis, but they allow you to run background tasks in multiple processes, and even in multiple servers. For simpler cases, using `BackgroundTasks` with FastAPI directly is enough.
