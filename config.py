from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")
    jwt_secret_key: str
    access_token_expire_minutes: int = 30

    app_title: str = "Reservation API"
    debug: bool = False
    database_url: str

settings = Settings()  # pyright: ignore[reportCallIssue]
