from typing import List, Optional

from app.models import Item
from app.schemas import ItemCreate, ItemUpdate
from sqlmodel import Session, select


async def create_item(session: Session, item_data: ItemCreate) -> Item:
	"""
	Creates a new Item in the database.
	Args:
		session (Session): Asynchronous SQLAlchemy/SQLModel session.
		item_data (ItemCreate): Data to create the new item.
	Returns: Item: The created Item object with the updated id.
	"""
	item = Item.from_orm(item_data)
	session.add(item)
	await session.commit()
	await session.refresh(item)
	return item


async def get_item(session: Session, item_id: int) -> Optional[Item]:
	"""
	Gets the Item by its ID.
	Args:
		session (Session): Asynchronous session.
		item_id (int): Item ID.
	Returns: Optional[Item]: The found Item or None if it does not exist.
	"""
	return await session.get(Item, item_id)


async def get_items(session: Session,
                    skip: int = 0,
                    limit: int = 100,
                    owner_id: Optional[int] = None,
                    search: Optional[str] = None,
                    order_by: Optional[str] = None,
                    direction: str = "asc", ) -> List[Item]:
	statement = select(Item)
	"""
	Gets a list of Items with pagination, search, and sorting capabilities.
	Args:
		session (Session): Asynchronous session.
		skip (int): Number of records to skip (offset).
		limit (int): Maximum number of records.
		owner_id (Optional[int]): Filter by owner.
		search (Optional[str]): Search by name.
		order_by (Optional[str]): Sort field (id, title, price, owner_id).
		direction (str): Sort direction ("asc" or "desc").
	Returns: List[Item]: List of found Items.
	"""
	if owner_id is not None:
		statement = statement.where(Item.owner_id == owner_id)
	
	if search:
		statement = statement.where(Item.title.contains(search))
	
	allowed_fields = {"id": Item.id,
	                  "title": Item.title,
	                  "price": Item.price,
	                  "owner_id": Item.owner_id}
	if order_by in allowed_fields:
		column = allowed_fields[order_by]
		if direction == "desc":
			statement = statement.order_by(column.desc())
		else:
			statement = statement.order_by(column.asc())
	
	statement = statement.offset(skip).limit(limit)
	
	result = await session.execute(statement)
	return result.scalars().all()


async def update_item(session: Session,
                      item_id: int,
                      item_data: ItemUpdate,
                      current_user_id: int) -> Optional[Item]:
	"""
	Updates an existing Item if the user is the owner.
	Args:
		session (Session): Asynchronous session.
		item_id (int): Item ID.
		item_data (ItemUpdate): Data to update.
		current_user_id (int): Current user ID.
	Returns: Optional[Item]: The updated Item or None if not found or
	not authorized.
	"""
	item = await session.get(Item, item_id)
	if not item:
		return None
	
	if item.owner_id != current_user_id:
		return None
	
	item_data_dict = item_data.dict(exclude_unset=True)
	for key, value in item_data_dict.items():
		setattr(item, key, value)
	
	session.add(item)
	await session.commit()
	await session.refresh(item)
	return item


async def delete_item(session: Session, item_id: int,
                      current_user_id: int) -> bool:
	"""
	Deletes the Item if the user is the owner.
	Args:
		session (Session): Asynchronous session.
		item_id (int): Item ID.
		current_user_id (int): Current user ID.
	Returns: bool: True if the delete is successful; False if the item
	is not found or there are no rights.
	"""
	item = await session.get(Item, item_id)
	if not item:
		return False
	
	if item.owner_id != current_user_id:
		return False
	
	await session.delete(item)
	await session.commit()
	return True
