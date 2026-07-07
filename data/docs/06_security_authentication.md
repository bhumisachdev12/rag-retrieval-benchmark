# Security and Authentication

FastAPI provides several tools, at different levels of abstraction, to implement security schemes.

## OAuth2

OAuth2 is a specification that defines several ways to handle authentication and authorization. It is quite an extensive specification and covers several complex use cases. It includes ways to authenticate using a "third party". That's what all the systems with "login with Facebook, Google, X (Twitter), GitHub" use underneath.

## OAuth2 with Password, Bearer

Let's use `OAuth2PasswordBearer` to handle this. `OAuth2PasswordBearer` is a class that takes several parameters as arguments, in this case, only one required: `tokenUrl`.

```python
from fastapi import Depends, FastAPI
from fastapi.security import OAuth2PasswordBearer

app = FastAPI()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")


@app.get("/items/")
async def read_items(token: str = Depends(oauth2_scheme)):
    return {"token": token}
```

## JWT tokens

JSON Web Tokens (JWT) is a standard to codify a JSON object in a long string without spaces. It doesn't look like anything, but you can decode it, and get the data you previously encoded. JWT means "JSON Web Tokens". A JWT looks like a long string of characters separated by dots (`.`), no spaces, that could look like: `eyJzdWIiOiIxMjM0NTY3ODkwIiwibmFtZSI6IkpvaG4gRG9lIiwiaWF0IjoxNTE2MjM5MDIyfQ`.

To get a signed JWT token you need to install `python-jose`. Then create a utility function to generate a new access token, encoding the given data, and returning a JWT.

## Password hashing

"Hashing" means converting some content (a password in this case) into a sequence of bytes (just a string) that looks like gibberish. Whenever you pass exactly the same content (exactly the same password) you get exactly the same gibberish. But you cannot convert from the gibberish back to the password.

FastAPI recommends using `passlib` with the `bcrypt` scheme:

```python
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
```

## Scopes

OAuth2 scopes are a mechanism to define specific sets of permissions. Even though they don't necessarily need to match any specific fine-grained permissions in your system, they can be tied to specific security permissions your application supports, for example: `read`, `write`, `admin`.

## Get current user

Update the dependency `get_current_user` to receive the same token as before, but this time, using an OAuth2 scope. Multiple scopes are passed as a space-separated string in the `Security` dependency.
