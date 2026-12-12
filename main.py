from fastapi import FastAPI
from database import Engine,Base
import models
from router import auth,expense


app=FastAPI(title="Personal Finance Management API")
app.include_router(auth.router)
app.include_router(expense.router)

Base.metadata.create_all(bind=Engine)

@app.get("/")
def root():
    return{
        "messege":"API running"
    }

@app.get("/about")
def root():
    return{
        "messege":"Ritesh is coding"
    }