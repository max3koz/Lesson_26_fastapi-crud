from typing import Optional

from sqlmodel import SQLModel


class ItemCreate(SQLModel):
	"""
	Schema for creating a new Item.	Used as an input model in POST requests.
	Attributes:
		title (str): Product name (required field).
		description (Optional[str]): Product description (optional field).
		price (float): Product price.
		owner_id (int): User ID of the owner.
	"""
	title: str
	description: Optional[str] = None
	price: float
	owner_id: int


class ItemRead(SQLModel):
	"""
	Schema for reading Item. Used as the output model in API responses.
	Attributes:
		id (int): Unique identifier for the item.
		title (str): Product name.
		description (Optional[str]): Product description.
		price (float): Product price.
		is_active (bool): Activity status (True = active).
		owner_id (int): User ID of the owner.
	"""
	id: int
	title: str
	description: Optional[str] = None
	price: float
	is_active: bool
	owner_id: int


class ItemUpdate(SQLModel):
	"""
	Schema for updating Item. Used as input model in PUT queries.
	All fields are optional so that only part of the data can be updated.
	Attributes:
		title (Optional[str]): New product title.
		description (Optional[str]): New product description.
		price (Optional[float]): New product price.
		is_active (Optional[bool]): New activity status.
	"""
	title: Optional[str] = None
	description: Optional[str] = None
	price: Optional[float] = None
	is_active: Optional[bool] = None
