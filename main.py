from enum import Enum
from typing import Annotated, Literal

from fastapi import Body, Cookie, FastAPI, Header, Path, Query
from pydantic import BaseModel, ConfigDict, EmailStr, Field

app = FastAPI(
    title="FastAPI Starter",
    description="A minimal FastAPI application.",
    version="0.1.0",
)

Username = Annotated[
    str,
    Field(
        min_length=3,
        max_length=32,
        pattern=r"^[A-Za-z0-9_]+$",
        description="3-32 letters, numbers, or underscores.",
        examples=["jane_doe"],
    ),
]
RegistrationPassword = Annotated[
    str,
    Field(
        min_length=8,
        max_length=128,
        description="Choose a password between 8 and 128 characters.",
        json_schema_extra={"writeOnly": True},
    ),
]


class UserRegister(BaseModel):
    model_config = ConfigDict(extra="forbid")

    username: Username
    email: Annotated[
        EmailStr,
        Field(description="A valid email address.", examples=["jane@example.com"]),
    ]
    password: RegistrationPassword


class UserRole(str, Enum):
    USER = "user"
    ADMIN = "admin"


class UserRegistrationResponse(BaseModel):
    message: str = "Registration payload is valid."
    username: str
    email: EmailStr
    role: UserRole = UserRole.ADMIN


class UserQueryParams(BaseModel):
    model_config = ConfigDict(extra="forbid")

    q: Annotated[
        str | None,
        Field(default=None, min_length=2, max_length=50, description="Optional search filter."),
    ] = None
    page: Annotated[
        int,
        Field(default=1, ge=1, description="Page number, starting at 1."),
    ] = 1
    page_size: Annotated[
        int,
        Field(default=20, ge=1, le=100, description="Number of results per page (1-100)."),
    ] = 20


class UserLookupResponse(BaseModel):
    user_id: int
    filters: UserQueryParams


class SessionCookieParams(BaseModel):
    session_id: Annotated[
        str | None,
        Field(
            default=None,
            min_length=16,
            max_length=128,
            description="Optional session token.",
        ),
    ] = None
    theme: Annotated[
        Literal["light", "dark"],
        Field(description="Preferred display theme."),
    ] = "light"


class RequestHeaderParams(BaseModel):
    user_agent: Annotated[
        str,
        Field(min_length=1, max_length=256, description="Client User-Agent header."),
    ]
    x_request_id: Annotated[
        str | None,
        Field(
            default=None,
            min_length=8,
            max_length=64,
            pattern=r"^[A-Za-z0-9._-]+$",
            description="Optional request ID containing letters, digits, dots, underscores, or hyphens.",
        ),
    ] = None


@app.get("/")
async def root() -> dict[str, str]:
    return {"message": "FastAPI is running"}


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/register", response_model=UserRegistrationResponse)
async def register_user(
    user: Annotated[
        UserRegister,
        Body(
            title="User registration",
            description="Registration details. This example validates the payload but does not save it.",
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
    ],
) -> UserRegistrationResponse:
    return UserRegistrationResponse(username=user.username, email=user.email)


@app.get("/api/users", response_model=UserQueryParams)
async def search_users(
    filters: Annotated[UserQueryParams, Query()],
) -> UserQueryParams:
    return filters


@app.get("/api/users/{user_id}", response_model=UserLookupResponse)
async def get_user(
    user_id: Annotated[
        int,
        Path(gt=0, description="The user ID must be a positive integer.", examples=[42]),
    ],
    filters: Annotated[UserQueryParams, Query()],
) -> UserLookupResponse:
    return UserLookupResponse(user_id=user_id, filters=filters)


@app.get("/api/session")
async def read_session(
    cookies: Annotated[SessionCookieParams, Cookie()],
) -> dict[str, str | bool]:
    return {
        "session_active": cookies.session_id is not None,
        "theme": cookies.theme,
    }


@app.get("/api/request-info")
async def read_request_info(
    headers: Annotated[RequestHeaderParams, Header()],
) -> dict[str, str | None]:
    return {
        "user_agent": headers.user_agent,
        "request_id": headers.x_request_id,
    }
