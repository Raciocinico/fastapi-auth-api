from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from .security import hash_password
from .security import verify_password
from .auth import create_access_token, get_current_user
from .database import engine, Base, get_db
from . import models, schemas


app = FastAPI()

Base.metadata.create_all(bind=engine)

@app.get("/")
def root():
    return {"message": "API funcionando 🚀"}

@app.post("/register")

def register(user: schemas.UserCreate, db: Session = Depends(get_db)):
    

    hashed_password = hash_password(user.password)

    new_user = models.User(
        email=user.email,
        password=user.password
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    

    return {"message": "Usuario creado"}

@app.post("/login")
def login(user: schemas.UserCreate, db: Session = Depends(get_db)):

    existing_user = db.query(models.User).filter(models.User.email == user.email).first()

    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")


    db_user = db.query(models.User).filter(models.User.email == user.email).first()

    if not db_user:
        return {"error": "Usuario no existe"}

    if not verify_password(user.password, db_user.password):
        return {"error": "Password incorrecto"}

    token = create_access_token(data={"sub": db_user.email})

    return {"access_token": token, "token_type": "bearer"}

@app.get("/profile")
def get_profile(current_user: models.User = Depends(get_current_user)):
    
    return {
        "id": current_user.id,
        "email": current_user.email
    }