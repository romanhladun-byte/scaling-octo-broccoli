from fastapi import FastAPI

from project.routers.cars import router

app = FastAPI()

app.include_router(router=router, prefix="/cars")
