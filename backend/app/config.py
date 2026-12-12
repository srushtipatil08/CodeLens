import os
from pathlib import Path
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    APP_NAME: str = "CodeLens"
    API_V1_STR: str = "/api"
    DEBUG: bool = True
    
    # Base paths
    BASE_DIR: Path = Path(__file__).resolve().parent.parent
    DATASETS_DIR: Path = BASE_DIR / "datasets"
    MODELS_DIR: Path = BASE_DIR / "models"
    DEMO_REPOS_DIR: Path = BASE_DIR / "demo_repos"
    TEMP_UPLOAD_DIR: Path = BASE_DIR / "temp_uploads"
    
    # Database
    DATABASE_URL: str = os.getenv("DATABASE_URL", f"sqlite:///{BASE_DIR / 'codelens.db'}")
    
    # Security and limits
    MAX_UPLOAD_SIZE_BYTES: int = 50 * 1024 * 1024  # 50 MB limit
    SUBPROCESS_TIMEOUT_SECONDS: int = 15
    MAX_FILE_SIZE_FOR_ANALYSIS_BYTES: int = 2 * 1024 * 1024  # 2 MB per python file
    
    # ML settings
    ACTIVE_MODEL_PATH: Path = MODELS_DIR / "defect_model.joblib"
    SCALER_PATH: Path = MODELS_DIR / "scaler.joblib"
    MODEL_METADATA_PATH: Path = MODELS_DIR / "model_metadata.json"
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()

# Ensure required directories exist
for path in [settings.DATASETS_DIR, settings.MODELS_DIR, settings.DEMO_REPOS_DIR, settings.TEMP_UPLOAD_DIR]:
    path.mkdir(parents=True, exist_ok=True)
