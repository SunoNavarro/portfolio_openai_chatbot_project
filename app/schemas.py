from pydantic import BaseModel, EmailStr, Field


class ChatRequest(BaseModel):
    message: str = Field(min_length=2, max_length=1000)
    customer_name: str | None = Field(default=None, max_length=80)


class Source(BaseModel):
    title: str
    content: str


class ChatResponse(BaseModel):
    answer: str
    sources: list[Source]
    used_openai: bool


class LeadRequest(BaseModel):
    name: str = Field(min_length=2, max_length=80)
    email: EmailStr = Field(max_length=120)
    message: str = Field(min_length=10, max_length=1000)


class LeadResponse(BaseModel):
    status: str
    message: str
