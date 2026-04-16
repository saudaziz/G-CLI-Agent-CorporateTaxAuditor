from src.agents.researcher import ResearcherAgent
from src.agents.executor import ExecutorAgent
from src.logic.models import NexusAuditTask, NexusReport
import asyncio

class NexusOrchestrator:
    def __init__(self):
        self.researcher = ResearcherAgent()
        self.executor = ExecutorAgent()

    async def run_audit(self, zip_code: str, state: str) -> NexusReport:
        task = NexusAuditTask(zip_code=zip_code, state=state)
        
        # Phase 1: Research
        research_data = await self.researcher.research(task)
        
        # Phase 2: Execution & Reporting
        report = self.executor.execute(research_data)
        
        return report

# Simple test runner
if __name__ == "__main__":
    async def main():
        orchestrator = NexusOrchestrator()
        report = await orchestrator.run_audit("90210", "CA")
        print(report.report_md)

    asyncio.run(main())
