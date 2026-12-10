from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")
    jwt_secret_key: str
    access_token_expire_minutes: int = 30
    smtp_host: str = "localhost"
    smtp_port: int = 1025
    mail_from: str = "noreply@reservation-api.local"
    cors_origins: list[str] = ["http://localhost:3000"]
    
    app_title: str = "Reservation API"
    debug: bool = False
    database_url: str

settings = Settings()  # pyright: ignore[reportCallIssue]
