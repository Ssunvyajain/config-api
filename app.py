from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import yaml
import os

load_dotenv()

app = FastAPI()

# Allow CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Default configuration
defaults = {
    "port": 8000,
    "workers": 1,
    "debug": False,
    "log_level": "info",
    "api_key": "default-secret-000"
}

# Load YAML configuration
config = defaults.copy()

if os.path.exists("config.development.yaml"):
    with open("config.development.yaml") as f:
        yaml_config = yaml.safe_load(f)
        if yaml_config:
            config.update(yaml_config)

# Load .env
if os.getenv("NUM_WORKERS"):
    config["workers"] = int(os.getenv("NUM_WORKERS"))

if os.getenv("APP_API_KEY"):
    config["api_key"] = os.getenv("APP_API_KEY")

# Load OS Environment Variables
if os.getenv("APP_PORT"):
    config["port"] = int(os.getenv("APP_PORT"))

if os.getenv("APP_DEBUG"):
    config["debug"] = os.getenv("APP_DEBUG").lower() in ["true", "1", "yes", "on"]

if os.getenv("APP_LOG_LEVEL"):
    config["log_level"] = os.getenv("APP_LOG_LEVEL")


@app.get("/effective-config")
def effective_config(set: list[str] = Query(default=[])):
    final = config.copy()

    for item in set:
        if "=" in item:
            key, value = item.split("=", 1)

            if key in ["port", "workers"]:
                final[key] = int(value)

            elif key == "debug":
                final[key] = value.lower() in ["true", "1", "yes", "on"]

            else:
                final[key] = value

    final["api_key"] = "****"

    return final