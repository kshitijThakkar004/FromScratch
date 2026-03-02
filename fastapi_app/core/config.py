from pydantic_settings import BaseSettings
# we are creating a class that inherits Base settings. This allows us to validate and load environment variables whenever we start.
class Settings(BaseSettings):
    DATABASE_URL:str
    APP_Name:str
    Debug:bool

    class Config:
        env_file=".env"

#This creates a global environment variable settings that will allow to check/validate variable upon startup.
settings=Settings()