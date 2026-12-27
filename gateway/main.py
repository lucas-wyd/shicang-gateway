import sys
from gateway.config import load_config
from gateway.corpus import load_corpus
from gateway.retrieval_pipeline.types import Candidate
from gateway.retrieval_pipeline.components.bm25 import BM25Retriever
from gateway.retrieval_pipeline.components.embedding import EmbeddingRetriever
from gateway.retrieval_pipeline.retrieval_manager import RetrievalManager

CONFIG_PATH = "config.toml"
RETRIEVAL_TOPK = 5

def main():
    if len(sys.argv) < 2:
        print("usage: python -m gateway.main <subcommand> [args]")
        sys.exit(1)

    try:    
        config = load_config(CONFIG_PATH)
        corpus_items = load_corpus(config.corpus_path)
    except (OSError, ValueError) as e:
        print(f"startup error: {e}")
        sys.exit(1)

    subcommand = sys.argv[1] 

    match subcommand:
        case "search":
            if len(sys.argv) != 3:
                print("usage: python -m gateway.main search <query>")             
                sys.exit(1)

            query = sys.argv[2]
            embedding_endpoint = config.ollama_endpoint
            embedding_model = config.embedding_model

            try:
                retrieval_manager = construct_retrieval_pipeline(corpus_items, embedding_endpoint, embedding_model)
                retrieval_results = retrieval_manager.search(query, RETRIEVAL_TOPK)
                print_retrieval_results(retrieval_results)
                sys.exit(0)
            except (OSError, ValueError) as e:
                print(f"retrieval error: {e}")
                sys.exit(1)
        case _:
            print("error: unknown command")
            sys.exit(1)

def construct_retrieval_pipeline(items: list[dict], endpoint: str, model: str) -> RetrievalManager:
    if not items or not endpoint or not model:
        raise ValueError("construction error: corpus_items/embedding_endpoint/embedding_model field is(are) empty") 

    bm25_retriever = BM25Retriever(items)
    embedding_retriever = EmbeddingRetriever(items, endpoint, model)
    retrieval_manager = RetrievalManager(bm25_retriever, embedding_retriever)

    return retrieval_manager

def print_retrieval_results(retrieval_results: list[Candidate]):
    for candidate in retrieval_results:
        print(f"title: {candidate.item["title"]}\nurl: {candidate.item["url"]}\nscore: {candidate.score:.4f}")

if __name__ == "__main__": 
    main()