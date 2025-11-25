import logging

import pytest
import pytest_asyncio
from app.database import engine
from app.main import app
from assertpy import assert_that
from httpx import ASGITransport, AsyncClient
from sqlmodel import SQLModel

# Configure logger
logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)


@pytest_asyncio.fixture(autouse=True, scope="module")
async def prepare_database():
	"""
	Fixture to prepare the database before running tests.
	Creates all tables before tests and drops them after.
	"""
	logger.info("Precondition step: Creating database tables for tests")
	async with engine.begin() as conn:
		await conn.run_sync(SQLModel.metadata.create_all)
	yield
	logger.info("Post condition step: Dropping database tables after tests")
	async with engine.begin() as conn:
		await conn.run_sync(SQLModel.metadata.drop_all)


@pytest.mark.asyncio
async def test_create_item_success():
	"""Verify that possible to create an item with valid data."""
	logger.info("Step 1: Sending POST request to create item")
	transport = ASGITransport(app=app)
	async with AsyncClient(transport=transport, base_url="http://test") as ac:
		response = await ac.post(
			"/items/",
			json={"title": "Test Item", "price": 10.5, "owner_id": 1}
		)
	logger.info("Step 2: Validating response status and body.")
	assert_that(response.status_code == 201).is_true()
	data = response.json()
	assert_that(data["title"] == "Test Item").is_true()
	assert_that(data["price"]).is_equal_to(10.5)
	assert_that(data["id"]).is_greater_than(0)


@pytest.mark.asyncio
async def test_create_item_missing_title():
	"""Verify that impossible tocreate item with missing required field."""
	logger.info("Step 1: Sending POST request without title")
	transport = ASGITransport(app=app)
	async with AsyncClient(transport=transport, base_url="http://test") as ac:
		response = await ac.post("/items/", json={"price": 5.0, "owner_id": 1})
	logger.info("Step 2: Validating response status.")
	assert_that(response.status_code == 422).is_true()


@pytest.mark.asyncio
async def test_create_item_invalid_price_type():
	"""Verify that imossible to create item with invalid type for 'price'."""
	logger.info("Step 1: Sending POST request with invalid price type")
	transport = ASGITransport(app=app)
	async with AsyncClient(transport=transport, base_url="http://test") as ac:
		response = await ac.post(
			"/items/",
			json={"title": "Bad Price", "price": "not-a-number", "owner_id": 1}
		)
	logger.info("Step 2: Validating response status")
	assert_that(response.status_code == 422).is_true()


@pytest.mark.asyncio
async def test_list_items_success():
	"""Verify that possible to get list of items."""
	logger.info("Step 1: Sending GET request to list items")
	transport = ASGITransport(app=app)
	async with AsyncClient(transport=transport, base_url="http://test") as ac:
		response = await ac.get("/items/")
	logger.info("Step 2: Validating response status and body")
	assert_that(response.status_code == 200).is_true()
	data = response.json()
	assert_that(data).is_instance_of(list)


@pytest.mark.asyncio
async def test_get_item_success():
	"""Verify that possible to retrieve an existing item by ID."""
	logger.info("Step 1: Creating item for retrieval test")
	transport = ASGITransport(app=app)
	async with AsyncClient(transport=transport, base_url="http://test") as ac:
		create_resp = await ac.post("/items/",
		                            json={"title": "GetMe",
		                                  "price": 5.0,
		                                  "owner_id": 1})
		item_id = create_resp.json()["id"]
		
		logger.info("Step 2: Sending GET request to retrieve item")
		resp = await ac.get(f"/items/{item_id}")
	
	logger.info("Step 3: Validating response status and body")
	assert_that(resp.status_code == 200).is_true()
	data = resp.json()
	assert_that(data["id"] == item_id).is_true()
	assert_that(data["title"] == "GetMe").is_true()


@pytest.mark.asyncio
async def test_get_item_not_found():
	"""Verify that impossible retrieve non-existing item."""
	logger.info("Step 1: Sending GET request for non-existing item")
	transport = ASGITransport(app=app)
	async with AsyncClient(transport=transport, base_url="http://test") as ac:
		response = await ac.get("/items/9999")
	logger.info("Step 2: Validating response status")
	assert_that(response.status_code == 404).is_true()


@pytest.mark.asyncio
async def test_update_item_success():
	"""Verify that possible to update existing item."""
	logger.info("Step 1: Creating item for update test")
	transport = ASGITransport(app=app)
	async with AsyncClient(transport=transport, base_url="http://test") as ac:
		create_resp = await ac.post(
			"/items/",
			json={"title": "Old", "price": 1.0, "owner_id": 1}
		)
		item_id = create_resp.json()["id"]
		
		logger.info("Step 2: Sending PUT request to update item")
		resp = await ac.put(f"/items/{item_id}",
		                    json={"title": "Updated",
		                          "price": 2.0,
		                          "owner_id": 1})
	
	logger.info("Step 3: Validating response status and body")
	assert_that(resp.status_code == 200).is_true()
	data = resp.json()
	assert_that(data["title"] == "Updated").is_true()
	assert_that(data["price"]).is_equal_to(2.0)


@pytest.mark.asyncio
async def test_update_item_not_found():
	"""Verify that impossible to update non-existing item."""
	logger.info("Step 1: Sending PUT request for non-existing item")
	transport = ASGITransport(app=app)
	async with AsyncClient(transport=transport, base_url="http://test") as ac:
		resp = await ac.put(
			"/items/9999",
			json={"title": "Nope", "price": 1.0, "owner_id": 1111}
		)
	logger.info("Step 2: Validating response status")
	assert_that(resp.status_code).is_in(403, 404)


@pytest.mark.asyncio
async def test_delete_item_success():
	"""Verify that possible to delete existing item."""
	logger.info("Step 1: Creating item for deletion test")
	transport = ASGITransport(app=app)
	async with AsyncClient(transport=transport, base_url="http://test") as ac:
		create_resp = await ac.post(
			"/items/",
			json={"title": "DeleteMe", "price": 3.0, "owner_id": 1}
		)
		item_id = create_resp.json()["id"]
		
		logger.info("Step 2: Sending DELETE request")
		resp = await ac.delete(f"/items/{item_id}")
		assert_that(resp.status_code).is_in(200, 204)
		
		logger.info("Step 3: Sending GET request to confirm deletion")
		resp2 = await ac.get(f"/items/{item_id}")
		assert_that(resp2.status_code == 404).is_true()


@pytest.mark.asyncio
async def test_delete_item_not_found():
	"""Verify that impossible to delete non-existing item."""
	logger.info("Step 1: Sending DELETE request for non-existing item")
	transport = ASGITransport(app=app)
	async with AsyncClient(transport=transport, base_url="http://test") as ac:
		resp = await ac.delete("/items/9999")
		
		logger.info("Step 2: Validating response status")
		assert_that(resp.status_code).is_in(403, 404)
