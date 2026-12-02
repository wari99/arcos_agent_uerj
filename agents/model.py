import logging
import os

from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger("arcos.model")

MODEL_NAME = os.getenv("ROOT_AGENT_MODEL", "")
PROVIDER = os.getenv("ROOT_AGENT_PROVIDER", "auto").strip().lower()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

if PROVIDER == "auto":
    if "gemini" in MODEL_NAME.lower():
        PROVIDER = "gemini"
    elif MODEL_NAME.lower().startswith(("gpt-", "o1", "o3", "o4")):
        PROVIDER = "openai"
    else:
        PROVIDER = "ollama"

if PROVIDER == "gemini":
    from langchain_google_genai import ChatGoogleGenerativeAI

    if GEMINI_API_KEY:
        logger.info(f"Modelo:{MODEL_NAME} (Gemini API)")
        model = ChatGoogleGenerativeAI(
            model=MODEL_NAME,
            api_key=GEMINI_API_KEY,
            temperature=1.0,
        )
    else:
        logger.info(f"Modelo:{MODEL_NAME} (Vertex AI)")
        model = ChatGoogleGenerativeAI(
            model=MODEL_NAME,
            vertexai=True,
            project=os.getenv("GOOGLE_CLOUD_PROJECT"),
            location=os.getenv("GOOGLE_CLOUD_LOCATION"),
            temperature=1.0,
        )
elif PROVIDER == "openai":
    from langchain_openai import ChatOpenAI

    logger.info(f"Modelo: {MODEL_NAME} (OpenAI)")
    model = ChatOpenAI(
        model=MODEL_NAME,
        api_key=OPENAI_API_KEY,
    )
elif PROVIDER == "ollama":
    logger.info(f"Modelo: {MODEL_NAME} (Ollama)")
    from langchain_ollama import ChatOllama

    model = ChatOllama(
        model=MODEL_NAME,
        base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"),
        num_ctx=16384,
        temperature=0.6,
        reasoning=False,
    )
else:
    raise ValueError(
        f"Unsupported ROOT_AGENT_PROVIDER '{PROVIDER}'. "
        "Choose 'auto', 'gemini', 'openai', or 'ollama'."
    )
