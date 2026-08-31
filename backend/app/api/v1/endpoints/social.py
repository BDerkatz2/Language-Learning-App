from fastapi import APIRouter

router = APIRouter()

@router.get("/friends")
async def get_friends():
    """Get user's friends list"""
    return {"message": "Get friends - to be implemented"}

@router.post("/friend-requests")
async def send_friend_request():
    """Send friend request"""
    return {"message": "Send friend request - to be implemented"}

@router.get("/search")
async def search_users():
    """Search for users"""
    return {"message": "Search users - to be implemented"}
