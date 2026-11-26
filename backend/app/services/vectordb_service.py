"""
ChromaDB vector database service.
"""

import chromadb
from chromadb.config import Settings

from app.config import settings
from app.services.embedding_service import embedding_service
from app.utils.logger import logger


class VectorDBService:
    """Service for vector database operations using ChromaDB."""

    def __init__(self):
        """Initialize ChromaDB client."""
        logger.info(f"Initializing ChromaDB at: {settings.CHROMA_PERSIST_DIR}")
        self.client = chromadb.Client(
            Settings(
                persist_directory=settings.CHROMA_PERSIST_DIR,
                anonymized_telemetry=False,
            )
        )

        # Create collections
        self.resources_collection = self._get_or_create_collection("learning_resources")
        logger.info("ChromaDB initialized successfully")

    def _get_or_create_collection(self, name: str):
        """Get or create a collection."""
        try:
            return self.client.get_or_create_collection(
                name=name, metadata={"hnsw:space": "cosine"}
            )
        except Exception as e:
            logger.error(f"Error creating collection {name}: {e}")
            raise

    def add_resource(
        self,
        resource_id: str,
        title: str,
        description: str,
        skills: list[str],
        metadata: dict,
    ) -> bool:
        """
        Add a learning resource to the vector database.

        Args:
            resource_id: Unique resource identifier
            title: Resource title
            description: Resource description
            skills: List of associated skills
            metadata: Additional metadata

        Returns:
            True if successful
        """
        try:
            # Create document text for embedding
            doc_text = f"{title}. {description}. Skills: {', '.join(skills)}"

            # Generate embedding
            embedding = embedding_service.encode_single(doc_text)

            # Ensure skills are in metadata for filtering
            if "skills" not in metadata:
                metadata["skills"] = ", ".join(skills)

            # Add to collection
            self.resources_collection.add(
                ids=[resource_id],
                embeddings=[embedding],
                documents=[doc_text],
                metadatas=[metadata],
            )

            logger.info(f"Added resource to vector DB: {resource_id}")
            return True
        except Exception as e:
            logger.error(f"Error adding resource to vector DB: {e}")
            return False

    def add_resources_batch(
        self, resource_ids: list[str], documents: list[str], metadatas: list[dict]
    ) -> bool:
        """
        Add multiple resources in batch.

        Args:
            resource_ids: List of resource IDs
            documents: List of document texts
            metadatas: List of metadata dicts

        Returns:
            True if successful
        """
        try:
            # Generate embeddings for all documents
            embeddings = embedding_service.encode(documents)
            embeddings_list = [emb.tolist() for emb in embeddings]

            # Add to collection
            self.resources_collection.add(
                ids=resource_ids,
                embeddings=embeddings_list,
                documents=documents,
                metadatas=metadatas,
            )

            logger.info(f"Added {len(resource_ids)} resources to vector DB")
            return True
        except Exception as e:
            logger.error(f"Error adding resources batch to vector DB: {e}")
            return False

    def search_resources(
        self, query: str, n_results: int = 10, skill_filter: str | None = None
    ) -> list[dict]:
        """
        Search for relevant resources.

        Args:
            query: Search query
            n_results: Number of results to return
            skill_filter: Optional skill name to filter by

        Returns:
            List of matching resources with metadata
        """
        try:
            # Generate query embedding
            query_embedding = embedding_service.encode_single(query)

            # Prepare where filter
            where_filter = None
            if skill_filter:
                where_filter = {"skills": {"$contains": skill_filter}}

            # Search
            results = self.resources_collection.query(
                query_embeddings=[query_embedding],
                n_results=n_results,
                where=where_filter,
            )

            # Format results
            formatted_results = []
            if results["ids"] and len(results["ids"][0]) > 0:
                for i in range(len(results["ids"][0])):
                    formatted_results.append(
                        {
                            "id": results["ids"][0][i],
                            "document": results["documents"][0][i],
                            "metadata": results["metadatas"][0][i],
                            "distance": (
                                results["distances"][0][i]
                                if "distances" in results
                                else None
                            ),
                        }
                    )

            logger.info(f"Found {len(formatted_results)} resources for query: {query}")
            return formatted_results
        except Exception as e:
            logger.error(f"Error searching vector DB: {e}")
            return []

    def delete_resource(self, resource_id: str) -> bool:
        """Delete a resource from the database."""
        try:
            self.resources_collection.delete(ids=[resource_id])
            logger.info(f"Deleted resource from vector DB: {resource_id}")
            return True
        except Exception as e:
            logger.error(f"Error deleting resource from vector DB: {e}")
            return False

    def get_collection_count(self) -> int:
        """Get the number of resources in the collection."""
        try:
            return self.resources_collection.count()
        except Exception as e:
            logger.error(f"Error getting collection count: {e}")
            return 0


# Export singleton instance
vectordb_service = VectorDBService()
