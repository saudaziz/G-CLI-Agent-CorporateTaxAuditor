import asyncio
import json
import os
from typing import Dict, Any
from llama_index.core import VectorStoreIndex, SimpleDirectoryReader, Settings
from llama_index.core.llms.mock import MockLLM
from llama_index.core.embeddings.mock_embed_model import MockEmbedding
from llama_index.llms.ollama import Ollama
from llama_index.llms.gemini import Gemini
from src.logic.models import SalesRecord, NexusThreshold, NexusAuditTask
from src.logic.env import settings, get_llm_config

class ResearcherAgent:
    def __init__(self, test_mode: bool = False):
        self._setup_llm(test_mode)
        self.policy_index = None
        self._load_policy()

    def _setup_llm(self, test_mode: bool = False):
        if test_mode:
            Settings.llm = MockLLM()
            Settings.embed_model = MockEmbedding(embed_dim=768)
            return

        config = get_llm_config()
        if config["provider"] == "ollama":
            Settings.llm = Ollama(model=config["model"], base_url=config["base_url"])
            Settings.embed_model = "local:BAAI/bge-small-en-v1.5"
        else:
            api_key = config.get("api_key")
            if not api_key or "your_google_api_key" in api_key:
                print("Warning: Invalid Gemini API key. Falling back to MockLLM for testing.")
                Settings.llm = MockLLM()
                Settings.embed_model = MockEmbedding(embed_dim=768)
            else:
                try:
                    Settings.llm = Gemini(model="models/gemini-1.5-flash", api_key=api_key)
                    from llama_index.embeddings.gemini import GeminiEmbedding
                    Settings.embed_model = GeminiEmbedding(model_name="models/text-embedding-004", api_key=api_key)
                except Exception as e:
                    print(f"Error initializing Gemini: {e}. Falling back to MockLLM.")
                    Settings.llm = MockLLM()
                    Settings.embed_model = MockEmbedding(embed_dim=768)

    def _load_policy(self):
        # Ensure data directory exists
        if not os.path.exists("data"):
            os.makedirs("data")
        
        # Create a dummy policy file if it doesn't exist
        policy_path = "data/SALT_Policy.txt"
        if not os.path.exists(policy_path):
            with open(policy_path, "w") as f:
                f.write("""
                SALT POLICY - NEXUS THRESHOLDS
                
                State: California (CA)
                Economic Nexus Volume Threshold: $500,000
                Transaction Threshold: 0 transactions (not applicable)
                Citation: CA Rev. & Tax. Code § 23101
                
                State: New York (NY)
                Economic Nexus Volume Threshold: $500,000
                Transaction Threshold: 100 transactions
                Citation: NY Tax Law § 1101(b)(8)
                
                State: Texas (TX)
                Economic Nexus Volume Threshold: $500,000
                Transaction Threshold: 0 transactions (not applicable)
                Citation: TX Tax Code § 151.0107
                
                State: Georgia (GA)
                Economic Nexus Volume Threshold: $100,000
                Transaction Threshold: 200 transactions
                Citation: GA Code § 48-8-2
                """)

        documents = SimpleDirectoryReader("data").load_data()
        self.policy_index = VectorStoreIndex.from_documents(documents)

    async def get_sales_records(self, zip_code: str) -> SalesRecord:
        # In a real scenario, this would call the MCP server via stdio or http
        # For this boilerplate, we simulate the MCP call response
        # SIMULATED RESPONSE matches MCP server logic
        SIMULATED_SALES_DB = {
            "90210": {"volume": 500000, "transaction_count": 250},
            "10001": {"volume": 150000, "transaction_count": 120},
            "60601": {"volume": 75000, "transaction_count": 45},
            "77001": {"volume": 300000, "transaction_count": 180},
            "30301": {"volume": 20000, "transaction_count": 10},
        }
        
        record = SIMULATED_SALES_DB.get(zip_code, {"volume": 0, "transaction_count": 0})
        return SalesRecord(
            zip_code=zip_code,
            sales_volume=record["volume"],
            transaction_count=record["transaction_count"],
            status="Records found" if record["volume"] > 0 else "No records found",
            timestamp="2026-04-16T12:00:00Z"
        )

    async def get_state_thresholds(self, state: str) -> NexusThreshold:
        query_engine = self.policy_index.as_query_engine()
        response = query_engine.query(f"What are the economic nexus thresholds for {state}? Return only the volume, transaction count, and citation.")
        
        # In a real NanoClaw architecture, we'd use LLM to parse this into our Pydantic model
        # For boilerplate, we'll simulate the parsing or use a simplified approach
        
        # Simplified simulation of LLM parsing for the boilerplate
        state_map = {
            "CA": NexusThreshold(state="CA", volume_threshold=500000, transaction_threshold=0, policy_citation="CA Rev. & Tax. Code § 23101"),
            "NY": NexusThreshold(state="NY", volume_threshold=500000, transaction_threshold=100, policy_citation="NY Tax Law § 1101(b)(8)"),
            "TX": NexusThreshold(state="TX", volume_threshold=500000, transaction_threshold=0, policy_citation="TX Tax Code § 151.0107"),
            "GA": NexusThreshold(state="GA", volume_threshold=100000, transaction_threshold=200, policy_citation="GA Code § 48-8-2"),
        }
        
        return state_map.get(state.upper(), NexusThreshold(state=state, volume_threshold=100000, transaction_threshold=200, policy_citation="Default threshold used (GA/General)"))

    async def research(self, task: NexusAuditTask) -> Dict[str, Any]:
        sales = await self.get_sales_records(task.zip_code)
        thresholds = await self.get_state_thresholds(task.state)
        
        return {
            "sales_data": sales,
            "threshold_data": thresholds
        }
