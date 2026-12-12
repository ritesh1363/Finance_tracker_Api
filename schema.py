from pydantic import BaseModel,Field
from typing import Literal



class user_create(BaseModel):
    email:str
    name:str
    password:str

class user_login(BaseModel):
    email:str
    password:str


class TransactionCreate(BaseModel):
    amount:float=Field(gt=0)
    type:Literal["Income","Expense"]
    category:str=Field(min_length=1)
    description:str | None=None