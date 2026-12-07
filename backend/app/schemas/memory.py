from pydantic import BaseModel, ConfigDict, Field, field_validator


class MemoryCreate(BaseModel):
    title: str = Field(min_length=1, max_length=300)
    text: str = Field(min_length=1, max_length=2_000_000)

    @field_validator("title")
    @classmethod
    def trim_title(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Title cannot be blank")
        return value


class MemoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    summary: str | None
    memory_type: str | None
    source_type: str | None
    keywords: list | None
    topics: list | None
    people: list | None
    organizations: list | None
    locations: list | None
    dates: list | None
    products: list | None
    entities: list | None
    language: str | None
    sentiment: str | None
    status: str


class MemoryUpdate(BaseModel):
    title: str = Field(min_length=1, max_length=300)
    text: str = Field(min_length=1, max_length=2_000_000)

    @field_validator("title")
    @classmethod
    def trim_title(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Title cannot be blank")
        return value
