from pydantic import BaseModel
from sqlalchemy import JSON, Column, String
from sqlmodel import Field, Relationship, SQLModel


class Category(SQLModel, table=True):
    __tablename__ = "categories"

    id: str = Field(sa_column=Column(String, primary_key=True))
    name: str
    links: list["Link"] = Relationship(back_populates="category")


class Link(SQLModel, table=True):
    __tablename__ = "links"

    id: int | None = Field(default=None, primary_key=True)
    url: str = Field(index=True, unique=True)
    title: str
    note: str | None = None
    tags: list[str] | None = Field(default=None, sa_column=Column(JSON, nullable=True))
    category_id: str = Field(foreign_key="categories.id", index=True)
    category: Category | None = Relationship(back_populates="links")


# ── Requests ──────────────────────────────────────────────


class CategoryCreate(BaseModel):
    id: str
    name: str


class LinkCreate(BaseModel):
    url: str
    title: str
    category_id: str
    note: str | None = None
    tags: list[str] | None = None


class LinkDelete(BaseModel):
    url: str


# ── Responses ─────────────────────────────────────────────


class CategoryResponse(BaseModel):
    id: str
    name: str


class LinkResponse(BaseModel):
    url: str
    title: str
    note: str | None = None
    tags: list[str] | None = None


class GroupedCategoryResponse(BaseModel):
    category: str
    id: str
    links: list[LinkResponse]


Category.model_rebuild()
Link.model_rebuild()
