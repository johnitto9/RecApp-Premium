"""
Knowledge base management for RAG system using ChromaDB and MiniLM
"""
import os

# Disable ChromaDB telemetry to avoid posthog errors
os.environ["ANONYMIZED_TELEMETRY"] = "False"
os.environ["CHROMA_SERVER_NOFILE"] = "1"

# Silence posthog telemetry errors
import logging
logging.getLogger("chromadb.telemetry.product.posthog").setLevel(logging.CRITICAL)
try:
    import chromadb
    CHROMADB_AVAILABLE = True
except ImportError:
    CHROMADB_AVAILABLE = False
    print("Warning: ChromaDB not available, RAG features disabled")

try:
    from sentence_transformers import SentenceTransformer
    SENTENCE_TRANSFORMERS_AVAILABLE = True
except ImportError:
    SENTENCE_TRANSFORMERS_AVAILABLE = False
    print("Warning: Sentence-transformers not available, using fallback embeddings")
from typing import List, Optional
import logging

logger = logging.getLogger(__name__)

class KnowledgeBase:
    def __init__(self, persist_directory: str = "./chroma_db"):
        self.persist_directory = persist_directory
        self.client = None
        self.collection = None
        self.embedder = None
        
    def initialize_vector_db(self) -> bool:
        """
        Initialize ChromaDB client, load embedding model, and setup collection
        """
        try:
            # Initialize ChromaDB client in persistent mode
            self.client = chromadb.PersistentClient(path=self.persist_directory)
            logger.info(f"ChromaDB client initialized with persist directory: {self.persist_directory}")
            
            # Load sentence transformer model
            self.embedder = SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')
            logger.info("MiniLM embedding model loaded successfully")
            
            # Get or create collection
            try:
                self.collection = self.client.get_collection(name="polizas")
                logger.info("Found existing 'polizas' collection")
                
                # Check if collection has documents
                collection_count = self.collection.count()
                if collection_count == 0:
                    logger.info("Collection is empty, loading documents...")
                    return self._load_documents()
                else:
                    logger.info(f"Collection contains {collection_count} documents")
                    return True
                    
            except Exception:
                # Collection doesn't exist, create it
                logger.info("Creating new 'polizas' collection")
                self.collection = self.client.create_collection(name="polizas")
                return self._load_documents()
                
        except Exception as e:
            logger.error(f"Error initializing vector database: {str(e)}")
            return False
    
    def _load_documents(self) -> bool:
        """
        Load and process documents from knowledge_base directory
        """
        try:
            knowledge_base_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "knowledge_base", "poliza_ejemplo.txt")
            
            if not os.path.exists(knowledge_base_path):
                logger.error(f"Knowledge base file not found: {knowledge_base_path}")
                return False
            
            # Read the document
            with open(knowledge_base_path, 'r', encoding='utf-8') as file:
                content = file.read()
            
            # Split content into chunks (by paragraphs in this case)
            chunks = self._split_into_chunks(content)
            
            if not chunks:
                logger.error("No chunks created from document")
                return False
            
            # Generate embeddings for all chunks
            embeddings = self.embedder.encode(chunks).tolist()
            
            # Create IDs for each chunk
            ids = [f"chunk_{i}" for i in range(len(chunks))]
            
            # Create metadata for each chunk
            metadatas = [{"source": "poliza_ejemplo.txt", "chunk_id": i} for i in range(len(chunks))]
            
            # Add to ChromaDB collection
            self.collection.add(
                documents=chunks,
                embeddings=embeddings,
                ids=ids,
                metadatas=metadatas
            )
            
            logger.info(f"Successfully loaded {len(chunks)} chunks into ChromaDB")
            return True
            
        except Exception as e:
            logger.error(f"Error loading documents: {str(e)}")
            return False
    
    def _split_into_chunks(self, text: str, chunk_size: int = 500) -> List[str]:
        """
        Split text into chunks. For now, split by double newlines (paragraphs)
        """
        # Split by double newlines first (paragraphs)
        paragraphs = [p.strip() for p in text.split('\n\n') if p.strip()]
        
        chunks = []
        current_chunk = ""
        
        for paragraph in paragraphs:
            # If adding this paragraph would exceed chunk_size, save current chunk and start new one
            if len(current_chunk) + len(paragraph) > chunk_size and current_chunk:
                chunks.append(current_chunk.strip())
                current_chunk = paragraph
            else:
                current_chunk += "\n\n" + paragraph if current_chunk else paragraph
        
        # Add the last chunk if it exists
        if current_chunk:
            chunks.append(current_chunk.strip())
        
        return chunks
    
    def query_knowledge_base(self, query_text: str, n_results: int = 1) -> Optional[str]:
        """
        Query the knowledge base and return the most relevant chunk
        """
        try:
            if not self.collection or not self.embedder:
                logger.error("Knowledge base not properly initialized")
                return None
            
            # Generate embedding for the query
            query_embedding = self.embedder.encode([query_text]).tolist()
            
            # Query ChromaDB
            results = self.collection.query(
                query_embeddings=query_embedding,
                n_results=n_results
            )
            
            if results['documents'] and len(results['documents'][0]) > 0:
                # Return the most relevant document
                return results['documents'][0][0]
            else:
                logger.warning("No relevant documents found for query")
                return None
                
        except Exception as e:
            logger.error(f"Error querying knowledge base: {str(e)}")
            return None

# Global instance
kb_instance = None

def initialize_vector_db() -> bool:
    """
    Initialize the global knowledge base instance
    """
    global kb_instance
    if not CHROMADB_AVAILABLE or not SENTENCE_TRANSFORMERS_AVAILABLE:
        logger.warning("ML dependencies not available, knowledge base disabled")
        return False
    kb_instance = KnowledgeBase()
    return kb_instance.initialize_vector_db()

def query_knowledge_base(query_text: str) -> Optional[str]:
    """
    Query the knowledge base using the global instance
    """
    global kb_instance
    if kb_instance is None:
        logger.error("Knowledge base not initialized")
        return None
    return kb_instance.query_knowledge_base(query_text)