from datetime import datetime

from pydantic import BaseModel, EmailStr, Field


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class ResearchCreate(BaseModel):
    topic: str = Field(min_length=3, max_length=1000)


class SourceResponse(BaseModel):
    url: str
    title: str | None = None
    excerpt: str | None = None

    class Config:
        from_attributes = True


class ResearchResponse(BaseModel):
    id: str
    topic: str
    status: str
    report_markdown: str | None = None
    error_message: str | None = None
    created_at: datetime
    completed_at: datetime | None = None
    sources: list[SourceResponse] = []

    class Config:
        from_attributes = True

