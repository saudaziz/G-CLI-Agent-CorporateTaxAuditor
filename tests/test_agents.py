import pytest
import asyncio
from src.agents.researcher import ResearcherAgent
from src.agents.executor import ExecutorAgent
from src.agents.orchestrator import NexusOrchestrator
from src.logic.models import NexusAuditTask, SalesRecord, NexusThreshold

@pytest.mark.asyncio
async def test_researcher_get_sales_records():
    researcher = ResearcherAgent(test_mode=True)
    sales = await researcher.get_sales_records("90210")
    assert isinstance(sales, SalesRecord)
    assert sales.zip_code == "90210"
    assert sales.sales_volume == 500000

@pytest.mark.asyncio
async def test_researcher_get_state_thresholds():
    researcher = ResearcherAgent(test_mode=True)
    thresholds = await researcher.get_state_thresholds("NY")
    assert isinstance(thresholds, NexusThreshold)
    assert thresholds.state == "NY"
    assert thresholds.volume_threshold == 500000
    assert thresholds.transaction_threshold == 100

def test_executor_determination():
    executor = ExecutorAgent()
    data = {
        "sales_data": SalesRecord(
            zip_code="10001",
            sales_volume=600000,
            transaction_count=50,
            status="Found",
            timestamp="now"
        ),
        "threshold_data": NexusThreshold(
            state="NY",
            volume_threshold=500000,
            transaction_threshold=100,
            policy_citation="NY Law"
        )
    }
    report = executor.execute(data)
    assert report.determination.is_nexus_triggered is True
    assert "meets or exceeds the threshold of $500,000.00" in report.determination.reasoning
    assert "**Nexus Triggered:** YES" in report.report_md

def test_executor_no_nexus():
    executor = ExecutorAgent()
    data = {
        "sales_data": SalesRecord(
            zip_code="30301",
            sales_volume=20000,
            transaction_count=10,
            status="Found",
            timestamp="now"
        ),
        "threshold_data": NexusThreshold(
            state="GA",
            volume_threshold=100000,
            transaction_threshold=200,
            policy_citation="GA Code"
        )
    }
    report = executor.execute(data)
    assert report.determination.is_nexus_triggered is False
    assert "**Nexus Triggered:** NO" in report.report_md

def test_executor_missing_keys():
    executor = ExecutorAgent()
    with pytest.raises(ValueError):
        executor.execute({"sales_data": SalesRecord(zip_code="10001", sales_volume=1000, transaction_count=1, status="Found", timestamp="now")})

@pytest.mark.asyncio
async def test_orchestrator_integration():
    orchestrator = NexusOrchestrator()
    # Force test mode on researcher
    orchestrator.researcher = ResearcherAgent(test_mode=True)
    report = await orchestrator.run_audit("60601", "CA")
    assert report.determination.sales_data.zip_code == "60601"
    assert "Nexus Determination Report" in report.report_md

@pytest.mark.asyncio
async def test_orchestrator_invalid_input():
    orchestrator = NexusOrchestrator()
    with pytest.raises(ValueError):
        await orchestrator.run_audit("", "CA")
