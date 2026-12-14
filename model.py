import os
from dotenv import load_dotenv #type: ignore
from langchain_groq import ChatGroq #type: ignore

# override = True -> the key in the .env file wins over any old key saved in Windows / PowerShell
load_dotenv(override = True)

_api_key = os.getenv("GROQ_API_KEY", "").strip().strip('"').strip("'")
if not _api_key:
    raise ValueError("Set GROQ_API_KEY in .env (see https://console.groq.com)")

# temperature = 0 -> the model picks tools in a stable, predictable way
model = ChatGroq(model = "openai/gpt-oss-120b", api_key = _api_key, temperature = 0)