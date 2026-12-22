import tomllib
from dataclasses import dataclass

@dataclass
class Config:
    corpus_path: str

def load_config(path: str = "config.toml") -> Config:
    with open(path, "rb") as f:
        data = tomllib.load(f)

    config = Config(corpus_path=data["corpus_path"])

    return config