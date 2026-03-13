from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select

from app.auth import require_token
from app.database import get_db_session
from app.models import Category, CategoryCreate, CategoryResponse, Link

router = APIRouter(prefix="/categories", tags=["categories"])


@router.get("", response_model=list[CategoryResponse])
async def list_categories(db: AsyncSession = Depends(get_db_session)):
    result = await db.execute(select(Category).order_by(Category.name))
    rows = result.scalars().all()
    return [CategoryResponse(id=r.id, name=r.name) for r in rows]


@router.post("", response_model=CategoryResponse, status_code=status.HTTP_201_CREATED)
async def create_category(
    body: CategoryCreate,
    db: AsyncSession = Depends(get_db_session),
    _token: str = Depends(require_token),
):
    category = Category(id=body.id, name=body.name)
    db.add(category)
    try:
        await db.commit()
        return CategoryResponse(id=body.id, name=body.name)
    except IntegrityError:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Category '{body.id}' already exists",
        )


@router.delete("/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_category(
    category_id: str,
    db: AsyncSession = Depends(get_db_session),
    _token: str = Depends(require_token),
):
    link_count_result = await db.execute(
        select(func.count()).select_from(Link).where(Link.category_id == category_id)
    )
    link_count = link_count_result.scalar_one()
    if link_count > 0:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cannot delete category with existing links",
        )

    category = await db.get(Category, category_id)
    if category is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found",
        )

    await db.delete(category)
    await db.commit()
