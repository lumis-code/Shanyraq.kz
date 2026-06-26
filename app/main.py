import subprocess
import sys
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI

from .auth.router import router as auth_router
from .database import Base, engine
from .shanyraks.router import router as shanyraks_router

BASE_DIR = Path(__file__).resolve().parent.parent


@asynccontextmanager
async def lifespan(app: FastAPI):
    subprocess.run([sys.executable, "-m", "alembic", "upgrade", "head"], cwd=str(BASE_DIR), check=False)
    yield


app = FastAPI(title="Shanyraq.kz", version="0.1.0", lifespan=lifespan)
app.include_router(auth_router, prefix="/auth/users")
app.include_router(shanyraks_router)


@app.get("/")
def read_root() -> dict:
    return {"message": "Shanyraq.kz API"}
