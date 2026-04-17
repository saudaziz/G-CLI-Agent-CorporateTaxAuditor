import logging
from pathlib import Path
from typing import Dict, Any
from llama_index.core import VectorStoreIndex, SimpleDirectoryReader, Settings
from llama_index.core.llms.mock import MockLLM
from llama_index.core.embeddings.mock_embed_model import MockEmbedding
from llama_index.llms.ollama import Ollama
from llama_index.llms.gemini import Gemini
from src.logic.models import SalesRecord, NexusThreshold, NexusAuditTask
from src.logic.env import get_llm_config, get_log_level

logging.basicConfig(level=get_log_level(), format='%(asctime)s %(levelname)s %(name)s: %(message)s', force=True)
logger = logging.getLogger(__name__)

class ResearcherAgent:
    def __init__(self, test_mode: bool = False):
        self._setup_llm(test_mode)
        self.policy_index = None
        self._load_policy()

    def _setup_llm(self, test_mode: bool = False):
        logger.info("Initializing LLM configuration. test_mode=%s", test_mode)
        print(f"[ResearcherAgent] Initializing LLM configuration (test_mode={test_mode})")
        if test_mode:
            Settings.llm = MockLLM()
            Settings.embed_model = MockEmbedding(embed_dim=768)
            logger.info("Mock LLM configured for test mode.")
            print("[ResearcherAgent] Mock LLM configured for test mode.")
            return

        config = get_llm_config()
        if config["provider"] == "ollama":
            Settings.llm = Ollama(model=config["model"], base_url=config["base_url"])
            Settings.embed_model = "local:BAAI/bge-small-en-v1.5"
            logger.info("Configured Ollama LLM with model %s", config["model"])
            print(f"[ResearcherAgent] Configured Ollama LLM with model {config['model']}")
            return

        api_key = config.get("api_key")
        if not api_key or api_key.startswith("your_"):
            logger.warning("Invalid Gemini API key or placeholder detected. Falling back to MockLLM for testing.")
            print("[ResearcherAgent] Invalid Gemini API key or placeholder detected. Falling back to MockLLM for testing.")
            Settings.llm = MockLLM()
            Settings.embed_model = MockEmbedding(embed_dim=768)
            return

        try:
            Settings.llm = Gemini(model="models/gemini-1.5-flash", api_key=api_key)
            from llama_index.embeddings.gemini import GeminiEmbedding
            Settings.embed_model = GeminiEmbedding(model_name="models/text-embedding-004", api_key=api_key)
            logger.info("Configured Gemini LLM successfully.")
            print("[ResearcherAgent] Configured Gemini LLM successfully.")
        except Exception as exc:
            logger.exception("Error initializing Gemini; falling back to MockLLM.")
            print(f"[ResearcherAgent] Error initializing Gemini: {exc}. Falling back to MockLLM.")
            Settings.llm = MockLLM()
            Settings.embed_model = MockEmbedding(embed_dim=768)

    def _load_policy(self):
        project_root = Path(__file__).resolve().parents[2]
        data_dir = project_root / "data"
        data_dir.mkdir(parents=True, exist_ok=True)
        logger.info("Loading policy data from %s", data_dir)
        print(f"[ResearcherAgent] Loading policy data from {data_dir}")

        policy_path = data_dir / "SALT_Policy.txt"
        if not policy_path.exists():
            policy_path.write_text("""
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

        documents = SimpleDirectoryReader(str(data_dir)).load_data()
        self.policy_index = VectorStoreIndex.from_documents(documents)

    async def get_sales_records(self, zip_code: str) -> SalesRecord:
        logger.info("Retrieving sales records for zip_code=%s", zip_code)
        print(f"[ResearcherAgent] Retrieving sales records for zip_code={zip_code}")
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
        logger.info("Retrieving state thresholds for %s", state)
        print(f"[ResearcherAgent] Retrieving state thresholds for {state}")
        query_engine = self.policy_index.as_query_engine()
        response = query_engine.query(
            f"What are the economic nexus thresholds for {state}? Return only the volume, transaction count, and citation."
        )
        logger.debug("Policy query response: %s", response)

        # In a real NanoClaw architecture, we'd use LLM to parse this into our Pydantic model
        # For boilerplate, we'll simulate the parsing or use a simplified approach
        
        # Simplified simulation of LLM parsing for the boilerplate
        state_map = {
            "CA": NexusThreshold(state="CA", volume_threshold=500000, transaction_threshold=0, policy_citation="CA Rev. & Tax. Code § 23101"),
            "NY": NexusThreshold(state="NY", volume_threshold=500000, transaction_threshold=100, policy_citation="NY Tax Law § 1101(b)(8)"),
            "TX": NexusThreshold(state="TX", volume_threshold=500000, transaction_threshold=0, policy_citation="TX Tax Code § 151.0107"),
            "GA": NexusThreshold(state="GA", volume_threshold=100000, transaction_threshold=200, policy_citation="GA Code § 48-8-2"),
        }

        return state_map.get(
            state.upper(),
            NexusThreshold(
                state=state.upper(),
                volume_threshold=100000,
                transaction_threshold=200,
                policy_citation="Default threshold used (GA/General)"
            )
        )

    async def research(self, task: NexusAuditTask) -> Dict[str, Any]:
        logger.info("Research phase starting for task: %s", task)
        print(f"[ResearcherAgent] Starting research for task zip_code={task.zip_code}, state={task.state}")
        sales = await self.get_sales_records(task.zip_code)
        thresholds = await self.get_state_thresholds(task.state)
        logger.info("Research phase complete for task: %s", task)
        print("[ResearcherAgent] Research phase complete.")

        return {
            "sales_data": sales,
            "threshold_data": thresholds
        }
