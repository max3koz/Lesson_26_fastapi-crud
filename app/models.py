from typing import Optional

from sqlmodel import SQLModel, Field


class Item(SQLModel, table=True):
	"""The `item` table model for storing products in the database."""
	id: Optional[int] = Field(default=None, primary_key=True)
	title: str
	description: Optional[str] = None
	price: float
	is_active: bool = True
	owner_id: int = Field(index=True)
