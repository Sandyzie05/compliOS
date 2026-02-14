from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "postgresql://complios:complios_dev@localhost:5432/complios"
    app_name: str = "CompliOS"
    debug: bool = False

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
