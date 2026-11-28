# FastAPI Starter

This project is a minimal FastAPI application which demonstrates Pydantic models,
request validation, and FastAPI's `Annotated` syntax.

## Run the application

```bash
pip install fastapi "pydantic[email]" uvicorn
uvicorn main:app --reload
```

Open:

- API documentation: `http://127.0.0.1:8000/docs`
- Alternative documentation: `http://127.0.0.1:8000/redoc`

## `Annotated` kya hai?

`Annotated` ek Python wrapper hai. Iska use a type ke saath validation aur
metadata attach karne ke liye kiya jaata hai:

```python
from typing import Annotated
from pydantic import Field

Username = Annotated[
    str,
    Field(
        min_length=3,
        max_length=32,
        pattern=r"^[A-Za-z0-9_]+$",
    ),
]
```

Here, `Username` ka actual Python type `str` hai. `Field(...)` us field ke liye
constraints aur Swagger/OpenAPI metadata provide karta hai.

`Annotated` sirf FastAPI-specific wrapper nahi hai. Iske alag alag type
annotations ko multiple tools share kar sakte hain. FastAPI `Annotated` ke andar
diye gaye `Query`, `Path`, `Header`, `Cookie`, `Body`, aur `Field` metadata ko
request parsing aur validation ke liye use karta hai.

```python
value: Annotated[str, Field(min_length=3)]
```

## `Field` aur Pydantic validation

`Field` values ko validate karta hai aur API documentation mein metadata set karta
hai. Is project mein `Field` ke different options use hue hain:

| Option | Purpose |
|---|---|
| `default` | Missing value ke liye default set karta hai |
| `min_length` / `max_length` | String ki minimum aur maximum length validate karta hai |
| `ge` | Number greater than or equal to value honi chahiye |
| `gt` | Number strictly greater than value honi chahiye |
| `le` | Number less than or equal to value honi chahiye |
| `pattern` | String ke liye regular-expression validation |
| `description` | FastAPI docs mein field ka description |
| `examples` | Swagger/OpenAPI examples |
| `json_schema_extra={"writeOnly": True}` | Password jaise write-only fields ko mark karta hai |

Example:

```python
username: Username
password: RegistrationPassword
```

## `Query`

`Query` URL query string parameters ko receive aur validate karta hai.
Example URL:

```text
/api/users?q=jane&page=2&page_size=20
```

Is project mein `q`, `page`, aur `page_size` ek Pydantic model ke andar hain:

```python
filters: Annotated[UserQueryParams, Query()]
```

`UserQueryParams`:

- `q` optional hai aur default `None` hai
- `page` ka default `1` aur minimum `1` hai
- `page_size` ka default `20` aur range `1` se `100` hai
- `extra="forbid"` ki wajah se unknown fields reject hote hain

## `Path`

`Path` URL path parameters ke liye use hota hai.

```python
user_id: Annotated[
    int,
    Path(gt=0, description="The user ID must be a positive integer."),
]
```

Is example mein `/api/users/{user_id}` se positive integer receive hota hai.
`gt=0` ka matlab `user_id` zero ya negative nahi ho sakta.

## `Body`

`Body` request ka JSON payload accept karta hai aur Swagger/OpenAPI documentation
ke liye description aur examples set karta hai.

```python
user: Annotated[
    UserRegister,
    Body(
        title="User registration",
        description="Registration details.",
        openapi_examples={
            "new_user": {
                "summary": "Example registration",
                "value": {
                    "username": "jane_doe",
                    "email": "jane@example.com",
                    "password": "example-password",
                },
            }
        },
    ),
]
```

`/api/register` endpoint mein `UserRegister` ek plain Pydantic model hai. FastAPI
`Body` ke saath ise JSON request body ke liye validate karta hai.

`Body` ka `openapi_examples` documentation mein example values dikhane ke liye
use hota hai. Ye browser se request automatically send nahi karta aur submitted
JSON ko validate karne ke baad Pydantic model mein convert karta hai.

Plain parameters ko bhi request body bana sakte hain:

```python
class UserRegister(BaseModel):
    model_config = ConfigDict(extra="forbid")

    username: Username
    email: EmailStr
    password: RegistrationPassword
```

## `Cookie`

`Cookie` HTTP cookies ko accept aur validate karta hai. Cookie model mein har
cookie name ek Pydantic field hota hai.

```python
cookies: Annotated[SessionCookieParams, Cookie()]
```

`SessionCookieParams` mein:

- `session_id` optional hai
- `session_id` ki length `16` se `128` characters ke beech honi chahiye
- `theme` optional model field hai jiska default `"light"` hai
- `theme` sirf `"light"` ya `"dark"` accept karta hai

Example request cookie:

```text
Cookie: session_id=abcdefghijklmnop; theme=dark
```

Cookie Pydantic models ko bhi validation aur `extra="forbid"` ke saath bana
sakte hain:

```python
class SessionCookieParams(BaseModel):
    model_config = ConfigDict(extra="forbid")

    session_id: Annotated[
        str | None,
        Field(default=None, min_length=16, max_length=128),
    ] = None
    theme: Literal["light", "dark"] = "light"
```

FastAPI field name se cookie ka naam derive karta hai. Agar Python attribute aur
cookie name exact same nahi hain, toh `AliasChoices` ya field alias metadata use
ki ja sakti hai.

## `Header`

`Header` HTTP request headers ko accept aur validate karta hai.

```python
headers: Annotated[RequestHeaderParams, Header()]
```

`RequestHeaderParams` mein:

- `user_agent` required hai
- `x_request_id` optional hai
- request ID letters, digits, dots, underscores, aur hyphens accept karta hai
- unknown fields `extra="forbid"` ke wajah se reject hote hain

Example headers:

```text
User-Agent: FastAPI-Client
X-Request-Id: request-12345
```

Pydantic model ka underscore field FastAPI mein hyphenated header mein convert ho
sakta hai:

```python
class RequestHeaderParams(BaseModel):
    model_config = ConfigDict(extra="forbid")

    user_agent: Annotated[
        str,
        Field(min_length=1, max_length=256),
    ]
    x_request_id: Annotated[
        str | None,
        Field(default=None, pattern=r"^[A-Za-z0-9._-]+$"),
    ] = None
```

`Header()` underscore-to-hyphen conversion aur HTTP header extraction handle
karta hai.

## Optional values

Optional field ko do cheezein clearly batani padti hain:

1. Type mein `None` allowed hona chahiye:

```python
str | None
```

2. Missing value ke liye default hona chahiye:

```python
Field(default=None)
```

Required field ka `default` nahi diya jaata:

```python
user_agent: Annotated[str, Field(min_length=1)]
```

Model fields mein useful pattern ye hai:

```python
value: Annotated[str | None, Field(default=None)] = None
```

## Extra fields aur validation

Har Pydantic model mein `extra="forbid"` use kiya gaya hai jahan unknown user
input ko reject karna zaroori hai:

```python
model_config = ConfigDict(extra="forbid")
```

Ye especially body, query, cookie, aur header models ke liye useful hai:

- `UserRegister`: unknown JSON properties reject
- `UserQueryParams`: unknown query parameters reject
- `SessionCookieParams`: unknown cookie fields reject
- `RequestHeaderParams`: unknown header model fields reject

## Endpoints in this project

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/` | Basic running message |
| `GET` | `/health` | Health status |
| `POST` | `/api/register` | Pydantic request body plus OpenAPI example |
| `GET` | `/api/users` | Query Pydantic model |
| `GET` | `/api/users/{user_id}` | Path plus Query parameters |
| `GET` | `/api/session` | Cookie Pydantic model |
| `GET` | `/api/request-info` | Header Pydantic model |

## Summary

- `Annotated` type ke saath validation aur metadata combine karta hai
- `Field` Pydantic constraints aur OpenAPI metadata deta hai
- `Query` URL query parameters parse karta hai
- `Path` URL path values parse aur validate karta hai
- `Body` JSON body receive karta hai aur Swagger examples provide karta hai
- `Cookie` HTTP cookies ko Pydantic model ke through validate karta hai
- `Header` HTTP headers ko Pydantic model ke through validate karta hai
- Pydantic models optional fields aur `extra="forbid"` ke saath strict validation
  de sakte hain
