# WebSockets

You can use WebSockets with FastAPI. WebSocket is a protocol that allows full-duplex communication between a client and a server over a single, long-lived connection, unlike the request/response cycle of standard HTTP.

## Install dependencies

Make sure you create a virtual environment, activate it, and install `websockets`:

```
pip install websockets
```

## WebSockets client

In production, you would have a frontend created with a modern framework like React, Vue.js, or Angular. To keep things simple here, we'll use only pure JavaScript in an HTML document.

## Create a websocket

In your FastAPI application, create a `websocket`:

```python
from fastapi import FastAPI, WebSocket

app = FastAPI()


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    while True:
        data = await websocket.receive_text()
        await websocket.send_text(f"Message text was: {data}")
```

## Await for messages and send messages

In your WebSocket route you can `await` for messages and send messages. You can receive and send binary, text, and JSON data.

## Handling disconnections and multiple clients

When a WebSocket connection is closed, the `await websocket.receive_text()` will raise a `WebSocketDisconnect` exception, which you can then catch and handle.

```python
from fastapi import WebSocketDisconnect

@app.websocket("/ws/{client_id}")
async def websocket_endpoint(websocket: WebSocket, client_id: int):
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            await manager.broadcast(f"Client #{client_id} says: {data}")
    except WebSocketDisconnect:
        manager.disconnect(websocket)
        await manager.broadcast(f"Client #{client_id} left the chat")
```

To handle and think about multiple WebSocket connections and even broadcast messages to several clients, you can build a connection manager class that keeps track of active connections in a `list` of `WebSocket` objects, and has methods to connect, disconnect and broadcast messages.
