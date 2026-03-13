from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from sqlmodel import select

from app.auth import require_token
from app.database import get_db_session
from app.models import (
    Category,
    GroupedCategoryResponse,
    Link,
    LinkCreate,
    LinkDelete,
    LinkResponse,
)

router = APIRouter(prefix="/links", tags=["links"])


@router.get("", response_model=list[GroupedCategoryResponse])
async def list_links(db: AsyncSession = Depends(get_db_session)):
    result = await db.execute(
        select(Category)
        .options(selectinload(Category.links))
        .order_by(Category.name)
    )
    categories = result.scalars().all()

    grouped: list[GroupedCategoryResponse] = []
    for category in categories:
        ordered_links = sorted(category.links, key=lambda link: link.title.lower())
        grouped.append(
            GroupedCategoryResponse(
                category=category.name,
                id=category.id,
                links=[
                    LinkResponse(
                        url=link.url,
                        title=link.title,
                        note=link.note,
                        tags=link.tags,
                    )
                    for link in ordered_links
                ],
            )
        )

    return grouped


@router.post("", response_model=LinkResponse, status_code=status.HTTP_201_CREATED)
async def create_link(
    body: LinkCreate,
    db: AsyncSession = Depends(get_db_session),
    _token: str = Depends(require_token),
):
    category = await db.get(Category, body.category_id)
    if category is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Category '{body.category_id}' not found",
        )

    db.add(
        Link(
            url=body.url,
            title=body.title,
            note=body.note,
            tags=body.tags,
            category_id=body.category_id,
        )
    )
    try:
        await db.commit()
        return LinkResponse(
            url=body.url, title=body.title, note=body.note, tags=body.tags
        )
    except IntegrityError:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Link '{body.url}' already exists",
        )


@router.delete("", status_code=status.HTTP_204_NO_CONTENT)
async def delete_link(
    body: LinkDelete,
    db: AsyncSession = Depends(get_db_session),
    _token: str = Depends(require_token),
):
    result = await db.execute(select(Link).where(Link.url == body.url))
    link = result.scalar_one_or_none()
    if link is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Link not found",
        )

    await db.delete(link)
    await db.commit()
