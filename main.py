from fastapi import FastAPI
from fastapi.params import Depends



app = FastAPI(
    title="FlowForge",
    dependencies=[
    ],
    redirect_slashes=True,
)



@app.get("/")
def read_root():
    return {"Hello": "World"}
