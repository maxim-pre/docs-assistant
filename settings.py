from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")

    azure_openai_endpoint: str 
    azure_openai_api_key: str
    project_endpoint: str 


settings = Settings()