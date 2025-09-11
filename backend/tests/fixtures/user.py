# @pytest.fixture
# def user_data():
#     return {"email": "test@local.com"}
#     # return User(email="test@local.com")


# @pytest_asyncio.fixture
# async def create_test_user(db_session, user_data):
#     user = User(**user_data)

#     await db_session.add(user)
#     await db_session.commit()
#     await db_session.refresh(user)

#     return user
