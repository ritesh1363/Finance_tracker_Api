from fastapi import APIRouter,Depends
from sqlalchemy import select
from schema import user_create,user_login
from sqlalchemy.orm import Session
from database import get_db
from models import users
from security import hash_password,verify_password,create_access_token,get_current_user



router=APIRouter(prefix="/auth",tags=["Authentication"])

@router.post("/register")
def register(user:user_create,db:Session=Depends(get_db)):

    password=hash_password(user.password)

    new_user=users(
        Name=user.name,
        email=user.email,
        hash_password=password
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return{
        "Messege":"User register successfully",
        "user_id":new_user.id
    }

@router.post("/login")
def login(user:user_login,db:Session=Depends(get_db)):
    db_user=db.execute(select(users).where(users.email==user.email)).scalar_one_or_none()

    if not db_user:
        return{
            "error":"Invalid email or password"
        }

    if not verify_password(user.password,db_user.hash_password):
        return{
            "error":"Invalid email or password"
        }

    ##token generate
    token=create_access_token(db_user.id)
    return{
        "messege":"Login successfull",
        "access token":token
    }

@router.get("/me")
def profile(current_user:users=Depends(get_current_user)):
    return{
        "id":current_user.id,
        "email":current_user.email,
        "name":current_user.Name
    }