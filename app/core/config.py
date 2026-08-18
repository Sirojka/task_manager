from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str = 'sqlite:///./data/task_manager.db'

    jwt_secret_key: str = 'change-me-please'
    jwt_algorithm: str = 'HS256'
    jwt_access_token_expire_minutes: int = 30

    model_config = SettingsConfigDict(env_file='.env', env_file_encoding='utf-8', extra='ignore')


settings = Settings()
