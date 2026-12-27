import tomllib
from dataclasses import dataclass

@dataclass
class Config:
    corpus_path: str
    ollama_endpoint: str
    embedding_model: str

def load_config(path: str = "config.toml") -> Config:
    with open(path, "rb") as f:
        data = tomllib.load(f)

    config = Config(corpus_path=data["corpus_path"], 
                    ollama_endpoint=data["ollama_endpoint"], 
                    embedding_model=data["embedding_model"],
                    )

    return config