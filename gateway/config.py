import tomllib
from dataclasses import dataclass

@dataclass
class Config:
    corpus_path: str
    llama_cpp_endpoint: str
    ollama_endpoint: str
    embedding_model: str
    refusal_threshold: float

def load_config(path: str = "config.toml") -> Config:
    with open(path, "rb") as f:
        data = tomllib.load(f)

    config = Config(corpus_path=data["corpus_path"], 
                    llama_cpp_endpoint=data["llama_cpp_endpoint"], 
                    ollama_endpoint=data["ollama_endpoint"], 
                    embedding_model=data["embedding_model"],
                    refusal_threshold=data["refusal_threshold"],
                    )

    return config