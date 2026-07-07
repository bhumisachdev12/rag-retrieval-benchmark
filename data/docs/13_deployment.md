# Deployment

Deploying a FastAPI application is relatively easy. There are several ways to do it depending on your use case and the tools that you use.

## What is Deployment

To **deploy** an application means to perform the necessary steps to make it **available to the users**. For a web API, it normally involves putting it in a remote machine, with a server program that provides good performance, stability, etc, so that your users can access the application efficiently and without interruptions or problems.

## ASGI Servers

FastAPI relies on ASGI standard, which requires an ASGI server to run, the two main ones are:

- **Uvicorn**: a lightning-fast ASGI server, built on `uvloop` and `httptools`.
- **Hypercorn**: an ASGI server also compatible with HTTP/2.

## Server Machine and Server Program

When you have a remote machine (in the cloud, on-premises, etc.) that machine is normally called a "server", but that word can also refer to the program running on that machine (e.g. Uvicorn). Keep in mind that when you hear "server" in general, it could refer to one of those two things.

## Deploy with containers (Docker)

A Docker image with FastAPI:

```dockerfile
FROM python:3.11

WORKDIR /code

COPY ./requirements.txt /code/requirements.txt

RUN pip install --no-cache-dir --upgrade -r /code/requirements.txt

COPY ./app /code/app

CMD ["fastapi", "run", "app/main.py", "--port", "80"]
```

Using containers, especially with Docker and Kubernetes, makes it relatively simple to deploy an application in one of those cloud providers.

## Number of processes / workers

Depending on how many CPU cores are available and your expected traffic, you can run multiple worker processes with something like:

```
fastapi run --workers 4 app/main.py
```

or with `gunicorn` managing multiple `uvicorn` workers.

## HTTPS

HTTPS is normally provided outside of your application code, by another tool. That tool could be a Traefik proxy, or it could be handled by a cloud provider as one of their services, without you having to change anything in the code of your FastAPI application.

## Recap

Using containers concepts you can not only reduce the risk of problems while developing and deploying your application in the most simple way, but you can also make sure you are using the same or a comparable environment locally and in your production system, avoiding surprises.
