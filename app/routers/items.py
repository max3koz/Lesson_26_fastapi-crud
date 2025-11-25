from typing import List, Optional

from app import crud
from app.database import get_session
from app.models import Item
from app.schemas import ItemRead, ItemCreate, ItemUpdate
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter()


@router.post("/", response_model=ItemRead, status_code=status.HTTP_201_CREATED)
async def create(item: ItemCreate,
                 session: AsyncSession = Depends(get_session),
                 current_user_id: int = Depends(lambda: 1), ):
	"""
	Create a new Item.
	Args:
		item (ItemCreate): Data to create a new item.
		session (AsyncSession): Asynchronous DB session.
		current_user_id (int): Current user ID (temporarily hardcoded).
	Returns: ItemRead: Item created.
	Raises: HTTPException(403): If the user does not have permission.
	"""
	created = await crud.create_item(session, item)
	return created


@router.get("/", response_model=List[ItemRead])
async def list_items(skip: int = 0,
                     limit: int = 10,
                     owner_id: Optional[int] = None,
                     search: Optional[str] = None,
                     order_by: Optional[str] = None,
                     direction: str = "asc",
                     session: AsyncSession = Depends(get_session), ):
	"""
	Get a list of products with pagination, search, and sorting.
	Args:
		skip (int): Number of records to skip (offset).
		limit (int): Maximum number of records.
		owner_id (Optional[int]): Filter by owner.
		search (Optional[str]): Search by name.
		order_by (Optional[str]): Field to sort by (id, title, price, owner_id).
		direction (str): Sort direction ("asc" or "desc").
		session (AsyncSession): Asynchronous database session.
	Returns: List[ItemRead]: List of products.
	"""
	return await crud.get_items(session,
	                            skip=skip,
	                            limit=limit,
	                            owner_id=owner_id,
	                            search=search,
	                            order_by=order_by,
	                            direction=direction, )


@router.get("/{item_id}", response_model=ItemRead)
async def read_item(item_id: int,
                    session: AsyncSession = Depends(get_session)):
	"""
	Get the item by its ID.
	Args:
		item_id (int): Item ID.
		session (AsyncSession): Asynchronous DB session.
	Returns: ItemRead: Item found.
	Raises: HTTPException(404): If the item is not found.
	"""
	item = await crud.get_item(session, item_id)
	if not item:
		raise HTTPException(status_code=404, detail="Item not found")
	return item


@router.put("/{item_id}", response_model=ItemRead)
async def update_item_endpoint(item_id: int,
                               item_update: ItemUpdate,
                               session: AsyncSession = Depends(get_session),
                               current_user_id: int = Depends(lambda: 1), ):
	"""
	Оновити існуючий товар.
    Args:
    	item_id (int): Ідентифікатор товару.
    	item_update (ItemUpdate): Дані для оновлення.
    	session (AsyncSession): Асинхронна сесія БД.
    	current_user_id (int): Ідентифікатор поточного користувача.
    Returns: ItemRead: Оновлений товар.
    Raises: HTTPException(403): Якщо користувач не є власником або товар
    не знайдено.
    """
	item = await crud.update_item(session, item_id, item_update,
	                              current_user_id)
	if not item:
		raise HTTPException(status_code=403,
		                    detail="Not authorized or item not found")
	return item


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_item_endpoint(
		item_id: int,
		session: AsyncSession = Depends(get_session),
		current_user_id: int = Depends(lambda: 1), ):
	"""
	Delete an item by its ID.
	Args:
		item_id (int): Item ID.
		session (AsyncSession): Asynchronous DB session.
		current_user_id (int): Current user ID.
	Returns: None: If the delete is successful.
	Raises: HTTPException(403): If the user is not the owner or the item
	is not found.
	"""
	success = await crud.delete_item(session, item_id, current_user_id)
	if not success:
		raise HTTPException(status_code=403,
		                    detail="Not authorized or item not found")
	return None
