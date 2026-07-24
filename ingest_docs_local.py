import os
from langchain_community.document_loaders import PyPDFDirectoryLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma

# Define directory paths
DOCS_DIR = "./neurodiversity_knowledge_base"
DB_DIR = "./neuro_db"

def main():
    # 1. Verify directory and load PDFs
    if not os.path.exists(DOCS_DIR):
        print(f"Error: The directory '{DOCS_DIR}' does not exist. Please create it first.")
        return
        
    print("📚 Loading PDF documents from knowledge base...")
    loader = PyPDFDirectoryLoader(DOCS_DIR)
    documents = loader.load()
    
    if not documents:
        print(f"Warning: No PDFs found in '{DOCS_DIR}'. Add your neurodiversity files there!")
        return
    print(f"✅ Loaded {len(documents)} pages successfully.")

    # 2. Split the text into digestible chunks
    print("✂️ Splitting document text into semantic chunks...")
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=600,
        chunk_overlap=100
    )
    chunks = text_splitter.split_documents(documents)
    print(f"✅ Created {len(chunks)} distinct chunks.")

    # 3. Load the completely free local embedding model
    print("🧠 Initializing HuggingFace embedding model (all-MiniLM-L6-v2)...")
    # This downloads a small, fast 30MB model that runs locally on your CPU
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

    # 4. Generate embeddings and save to the local database
    print("💾 Building and saving ChromaDB vector database...")
    db = Chroma.from_documents(chunks, embeddings, persist_directory=DB_DIR)
    print(f"🎉 Success! Your local database is built and saved at: {DB_DIR}")

if __name__ == "__main__":
    main()