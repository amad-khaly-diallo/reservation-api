from config import settings

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse


from routers import courts, bookings, auth


app = FastAPI(title=settings.app_title)

app.include_router(courts.router)
app.include_router(bookings.router)
app.include_router(auth.router)


@app.exception_handler(Exception)
async def unexpected_error_handler(request: Request, exc: Exception) -> JSONResponse:
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})


@app.get("/")
def home() -> dict:
    return {"message": "Bienvenue sur l'API de réservation"}


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}