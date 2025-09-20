from fastapi import FastAPI
from contextlib import asynccontextmanager
from .logging import setup_logging, LogEvent 
from .rate_limiting import limiter
from .api import register_routes  

setup_logging(LogEvent.INFO)

@asynccontextmanager
async def lifespan(app: FastAPI):
    from .database.core import engine, Base
    from .entitis import users 
    yield

app = FastAPI(lifespan=lifespan)

app.state.limiter = limiter

register_routes(app)
