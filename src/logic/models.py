from pydantic import BaseModel, Field
from typing import List, Optional

class SalesRecord(BaseModel):
    zip_code: str
    sales_volume: float
    transaction_count: int
    status: str
    timestamp: str

class NexusThreshold(BaseModel):
    state: str
    volume_threshold: float
    transaction_threshold: int
    policy_citation: str

class NexusAuditTask(BaseModel):
    zip_code: str
    state: str

class NexusDetermination(BaseModel):
    is_nexus_triggered: bool
    reasoning: str
    sales_data: SalesRecord
    threshold_data: NexusThreshold

class NexusReport(BaseModel):
    report_md: str
    determination: NexusDetermination
