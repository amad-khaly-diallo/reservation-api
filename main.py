from fastapi import FastAPI

app = FastAPI(title="Reservation API")

@app.get("/")
def home() -> dict:
    return {"message": "Bienvenue sur l'API de réservation :)"}