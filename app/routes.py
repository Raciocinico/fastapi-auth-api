from fastapi import APIRouter

router = APIRouter()

@router.get("/")
def root():
    return {"message": "Auth API running"}