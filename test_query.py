from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma

# Point to the exact directory that was just created
DB_DIR = "./neuro_db"

def main():
    print("🧠 Loading local embedding model...")
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    
    print("💾 Connecting to local ChromaDB...")
    db = Chroma(persist_directory=DB_DIR, embedding_function=embeddings)
    
    # A test query regarding neurodiversity
    query = "What are the core manifestations and strengths of ADHD?"
    print(f"\n🔍 Testing database search for: '{query}'\n")
    
    # Retrieve the top 2 closest context blocks from your PDF
    results = db.similarity_search(query, k=2)
    
    print("✨ RETRIEVED CONTEXT CHUNKS:")
    for i, doc in enumerate(results):
        print(f"\n--- Chunk {i+1} (Page {doc.metadata.get('page', 'Unknown')}) ---")
        print(doc.page_content.strip())
        print("-" * 40)

if __name__ == "__main__":
    main()