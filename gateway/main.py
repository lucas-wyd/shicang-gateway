import sys
import logging
from gateway.config import load_config
from gateway.corpus import load_corpus
from gateway.retrieval_pipeline.types import Candidate
from gateway.retrieval_pipeline.components.bm25 import BM25Retriever
from gateway.retrieval_pipeline.components.embedding import EmbeddingRetriever
from gateway.retrieval_pipeline.retrieval_manager import RetrievalManager


CONFIG_PATH = "config.toml"
RETRIEVAL_TOPK = 5

def main():
    logging.basicConfig(level=logging.INFO, format="%(message)s")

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
            reranker_endpoint = config.llama_cpp_endpoint
            embedding_endpoint = config.ollama_endpoint
            embedding_model = config.embedding_model
            refusal_threshold = config.refusal_threshold

            try:
                retrieval_manager = construct_retrieval_pipeline(corpus_items, reranker_endpoint, embedding_endpoint, embedding_model, refusal_threshold)
                retrieval_results = retrieval_manager.search(query, RETRIEVAL_TOPK)
                print_retrieval_results(retrieval_results)
                sys.exit(0)
            except (OSError, ValueError) as e:
                print(f"retrieval error: {e}")
                sys.exit(1)
        case _:
            print("error: unknown command")
            sys.exit(1)

def construct_retrieval_pipeline(items: list[dict], reranker_endpoint: str, embedding_endpoint: str, embedding_model: str, refusal_threshold: float) -> RetrievalManager:
    if not items or not reranker_endpoint or not embedding_endpoint or not embedding_model:
        raise ValueError("construction error: corpus_items/reranker_endpoint/embedding_endpoint/embedding_model field is(are) empty") 

    bm25_retriever = BM25Retriever(items)
    embedding_retriever = EmbeddingRetriever(items, embedding_endpoint, embedding_model)
    retrieval_manager = RetrievalManager(bm25_retriever, embedding_retriever, reranker_endpoint, refusal_threshold)

    return retrieval_manager

def print_retrieval_results(retrieval_results: list[Candidate]):
    if not retrieval_results:
        print("No relevant item(s) found")
    else:
        for candidate in retrieval_results:
            print(f"title: {candidate.item["title"]}\ndescription: {candidate.item["description"]}\ntags: {" ".join(candidate.item["tags"])}\nurl: {candidate.item["url"]}\nscore: {candidate.score:.4f}\n")

if __name__ == "__main__": 
    main()