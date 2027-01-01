from openai import OpenAI
from settings import settings 


EMBEDDING_MODEL = "text-embedding-3-small"

client = OpenAI(
    base_url=settings.azure_openai_endpoint, 
    api_key=settings.azure_openai_api_key, 
)

def embed(text:str) -> list[float]:
    """return embedding for a piece of text"""
    response = client.embeddings.create(model=EMBEDDING_MODEL, input=text)
    return response.data[0].embedding

if __name__ == "__main__":
    question = embed("How do I install FastAPI?")

    for text in [
        "Run pip install fastapi to get started",
        "Docker containers share the host's kernel",
        "My cat likes sleeping in the sun",
    ]:
        score = sum(a * b for a, b in zip(question, embed(text)))
        print(f"{score:.2f}  {text}")