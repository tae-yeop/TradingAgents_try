import chromadb
from chromadb.config import Settings
from openai import OpenAI
import os


class FinancialSituationMemory:
    def __init__(self, name, config):
        if config["backend_url"] == "http://localhost:11434/v1":
            self.embedding = "nomic-embed-text"
        else:
            self.embedding = "text-embedding-3-small"
        self.client = OpenAI(base_url=config["backend_url"])
        
        # Use persistent storage for long-term learning
        storage_path = config.get("memory_path", "./data/chromadb")
        os.makedirs(storage_path, exist_ok=True)
        
        self.chroma_client = chromadb.PersistentClient(path=storage_path)
        
        # Try to get existing collection or create new one
        try:
            self.situation_collection = self.chroma_client.get_collection(name=name)
            print(f"✅ Loaded existing memory: {name} ({self.situation_collection.count()} memories)")
        except:
            self.situation_collection = self.chroma_client.create_collection(name=name)
            print(f"🆕 Created new memory: {name}")

    def get_embedding(self, text):
        """Get OpenAI embedding for a text"""
        
        response = self.client.embeddings.create(
            model=self.embedding, input=text
        )
        return response.data[0].embedding

    def add_situations(self, situations_and_advice):
        """Add financial situations and their corresponding advice. Parameter is a list of tuples (situation, rec)"""

        situations = []
        advice = []
        ids = []
        embeddings = []

        offset = self.situation_collection.count()

        for i, (situation, recommendation) in enumerate(situations_and_advice):
            situations.append(situation)
            advice.append(recommendation)
            ids.append(str(offset + i))
            embeddings.append(self.get_embedding(situation))

        self.situation_collection.add(
            documents=situations,
            metadatas=[{"recommendation": rec} for rec in advice],
            embeddings=embeddings,
            ids=ids,
        )

    def get_memories(self, current_situation, n_matches=1):
        """Find matching recommendations using OpenAI embeddings"""
        query_embedding = self.get_embedding(current_situation)

        results = self.situation_collection.query(
            query_embeddings=[query_embedding],
            n_results=n_matches,
            include=["metadatas", "documents", "distances"],
        )

        matched_results = []
        for i in range(len(results["documents"][0])):
            matched_results.append(
                {
                    "matched_situation": results["documents"][0][i],
                    "recommendation": results["metadatas"][0][i]["recommendation"],
                    "similarity_score": 1 - results["distances"][0][i],
                }
            )

        return matched_results

    def get_memory_stats(self):
        """Get statistics about stored memories"""
        count = self.situation_collection.count()
        
        # Get storage path safely
        storage_path = "chromadb"
        try:
            if hasattr(self.chroma_client, 'get_settings'):
                settings = self.chroma_client.get_settings()
                if hasattr(settings, 'persist_directory'):
                    storage_path = settings.persist_directory
        except:
            pass
        
        return {
            "collection_name": self.situation_collection.name,
            "total_memories": count,
            "storage_type": "persistent",
            "storage_path": storage_path
        }

    def clear_memory(self):
        """Clear all memories from this collection (use with caution!)"""
        try:
            count = self.situation_collection.count()
            if count > 0:
                all_ids = [str(i) for i in range(count)]
                self.situation_collection.delete(ids=all_ids)
                print(f"🗑️  Cleared {count} memories from {self.situation_collection.name}")
            return count
        except Exception as e:
            print(f"⚠️  Error clearing memory: {e}")
            return 0


if __name__ == "__main__":
    # Example usage
    matcher = FinancialSituationMemory()

    # Example data
    example_data = [
        (
            "High inflation rate with rising interest rates and declining consumer spending",
            "Consider defensive sectors like consumer staples and utilities. Review fixed-income portfolio duration.",
        ),
        (
            "Tech sector showing high volatility with increasing institutional selling pressure",
            "Reduce exposure to high-growth tech stocks. Look for value opportunities in established tech companies with strong cash flows.",
        ),
        (
            "Strong dollar affecting emerging markets with increasing forex volatility",
            "Hedge currency exposure in international positions. Consider reducing allocation to emerging market debt.",
        ),
        (
            "Market showing signs of sector rotation with rising yields",
            "Rebalance portfolio to maintain target allocations. Consider increasing exposure to sectors benefiting from higher rates.",
        ),
    ]

    # Add the example situations and recommendations
    matcher.add_situations(example_data)

    # Example query
    current_situation = """
    Market showing increased volatility in tech sector, with institutional investors 
    reducing positions and rising interest rates affecting growth stock valuations
    """

    try:
        recommendations = matcher.get_memories(current_situation, n_matches=2)

        for i, rec in enumerate(recommendations, 1):
            print(f"\nMatch {i}:")
            print(f"Similarity Score: {rec['similarity_score']:.2f}")
            print(f"Matched Situation: {rec['matched_situation']}")
            print(f"Recommendation: {rec['recommendation']}")

    except Exception as e:
        print(f"Error during recommendation: {str(e)}")
