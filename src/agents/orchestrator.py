import logging

from src.agents.researcher import ResearcherAgent
from src.agents.executor import ExecutorAgent
from src.logic.env import get_log_level
from src.logic.models import NexusAuditTask, NexusReport

logging.basicConfig(level=get_log_level(), format='%(asctime)s %(levelname)s %(name)s: %(message)s', force=True)
logger = logging.getLogger(__name__)

class NexusOrchestrator:
    def __init__(self, test_mode: bool = False):
        self.researcher = ResearcherAgent(test_mode=test_mode)
        self.executor = ExecutorAgent()

    def _validate_input(self, zip_code: str, state: str) -> None:
        if not isinstance(zip_code, str) or not zip_code.strip():
            raise ValueError("zip_code must be a non-empty string")
        if not isinstance(state, str) or not state.strip():
            raise ValueError("state must be a non-empty string")

    async def run_audit(self, zip_code: str, state: str) -> NexusReport:
        self._validate_input(zip_code, state)
        zip_code = zip_code.strip()
        state = state.strip().upper()
        logger.info("Starting Nexus audit for zip_code=%s state=%s", zip_code, state)
        print(f"[Orchestrator] Starting audit for zip_code={zip_code}, state={state}")

        task = NexusAuditTask(zip_code=zip_code, state=state)

        # Phase 1: Research
        research_data = await self.researcher.research(task)
        logger.info("Research phase completed for zip_code=%s state=%s", zip_code, state)
        print("[Orchestrator] Research phase completed. Moving to execution.")

        # Phase 2: Execution & Reporting
        report = self.executor.execute(research_data)
        logger.info("Report generation completed for zip_code=%s state=%s", zip_code, state)
        print("[Orchestrator] Execution phase completed. Audit finished.")

        return report

# Simple test runner
if __name__ == "__main__":
    import asyncio

    async def main():
        orchestrator = NexusOrchestrator()
        report = await orchestrator.run_audit("90210", "CA")
        print(report.report_md)

    asyncio.run(main())
