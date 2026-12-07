from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "AI Research Agent"
    environment: str = "development"
    
    # LLM Provider Configuration
    llm_provider: str = "gemini"
    llm_primary_provider: str | None = None
    llm_fallback_provider: str = "openrouter"
    llm_fallback_enabled: bool = False
    llm_model: str = "openai/gpt-oss-20b:free"
    
    gemini_api_key: str | None = None
    gemini_model: str = "gemini-3.5-flash"
    openrouter_api_key: str | None = None
    groq_api_key: str | None = None
    groq_model: str = "openai/gpt-oss-120b"
    
    # Vector DB Configuration
    vector_db: str = "chroma"
    vector_db_fallback_enabled: bool = True
    vector_db_fallback: str = "pinecone"
    chroma_persist_directory: str = ".chroma_db"
    pinecone_api_key: str | None = None
    pinecone_index_name: str | None = None
    
    # Retrieval Fusion Configuration
    retrieval_fusion_enabled: bool = False
    retrieval_fusion_top_k: int = 5
    retrieval_final_k: int = 3  # chunks per local search (and after fusion)
    
    # Agent/API Constraints
    max_message_length: int = 10000
    max_agent_iterations: int = 5
    max_reflection_attempts: int = 2
    grounding_threshold: float = 0.70
    # Flag-only by default: the checker still runs and the UI shows what it found, but
    # the grounding gate does NOT rewrite the answer. In the baseline eval
    # (eval/baseline, REPORT.md) drafts were judged correct 21/22 and rewritten final
    # answers 11/22. Set GROUNDING_REWRITE_ENABLED=true to restore the rewrite.
    grounding_rewrite_enabled: bool = False
    # Retrieve evidence for every factual question, even when the model would answer
    # from memory, so that every non-trivial answer can be grounded and verified.
    force_research: bool = True
    
    # CORS
    cors_origins: list[str] = [
        "http://localhost:3000",
        "http://localhost:5173",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173"
    ]

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

settings = Settings()
