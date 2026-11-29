from typing import Annotated

from pydantic import BaseModel, EmailStr, Field


class UserIn(BaseModel):
    name: Annotated[str, Field(min_length=2, max_length=50)]
    email: Annotated[EmailStr, Field(description="A valid email address.")]
    password: Annotated[str, Field(min_length=8, max_length=128)]


class UserOut(BaseModel):
    name: Annotated[str, Field(min_length=2, max_length=50)]
    email: Annotated[EmailStr, Field(description="A valid email address.")]
