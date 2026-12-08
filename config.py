from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")

    app_title: str = "Reservation API"
    debug: bool = False
    database_url: str

settings = Settings()  # pyright: ignore[reportCallIssue]
