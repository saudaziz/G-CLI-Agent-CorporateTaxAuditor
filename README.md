
# Nexus Auditor - Tax Audit Group

The Nexus Auditor is an Agentic AI system designed to automate the cross-referencing of legacy ERP financial data with SALT (State and Local Tax) Policy documentation to determine Tax Nexus for various jurisdictions.

## Architecture
- **Orchestrator Agent**: Manages the workflow and delegates tasks.
- **Researcher Agent**: Pulls shipment/sales data from the Legacy ERP (via MCP Server) and queries tax policies using LlamaIndex RAG.
- **Executor Agent**: Analyzes the findings and generates a "Nexus Determination Report" in Markdown with citations.

---

## Prerequisites
- **Python 3.10+**
- **Node.js 18+ & npm**
- **Ollama** (optional, for local LLM usage)

---

## Installation

### 1. Python Environment (Agents & Logic)
From the project root:
```bash
python -m venv venv

# Windows (PowerShell):
.\venv\Scripts\Activate.ps1

# Windows (CMD):
.\venv\Scripts\activate.bat

# Unix/macOS:
source venv/bin/activate

pip install -r requirements.txt
```

### 2. MCP Server (Legacy ERP Simulator)
```bash
cd src/tools/mcp
npm install
npm run build
```

---

## Configuration

1. Copy the example environment file:
   ```bash
   cp .env.example .env
   ```
2. Edit `.env` and provide your configuration:
   - Set `LLM_PROVIDER` to `gemini` or `ollama`.
   - Add your `GOOGLE_API_KEY` if using Gemini.
   - Verify `OLLAMA_BASE_URL` if using Ollama.
   - Optionally set `FUNCTION_API_KEY` to protect the Azure Function endpoint.
   - Optionally set `LOG_LEVEL=DEBUG` to enable debug logging.

---

## Running the System

### 1. Start the MCP Server
The agents communicate with the MCP server via standard I/O in this boilerplate. However, for development testing, you can ensure it builds correctly:
```bash
cd src/tools/mcp
npm run build
```

### 2. Run a Nexus Audit
You can run the Orchestrator directly to test the flow from the **project root**:
```bash
# Ensure your venv is active and you are in the project root
python -m src.agents.orchestrator
```

### 3. Azure Function (Entry Point)
To run the Azure Function locally, you will need the [Azure Functions Core Tools](https://learn.microsoft.com/en-us/azure/azure-functions/functions-run-local).
```bash
func start
```
Then send a POST request to `http://localhost:7071/api/audit_task`:
```json
{
    "zip_code": "90210",
    "state": "CA"
}
```

---

## Sample Output
When running a nexus audit for Zip Code `90210` in `CA`, the system generates the following report:

```markdown
# Nexus Determination Report

## Summary
**Nexus Triggered:** YES
**State:** CA
**Zip Code:** 90210

## Reasoning
Sales volume of $500,000.00 meets or exceeds the threshold of $500,000.00.

## Data Comparison

| Metric | Recorded Value | State Threshold | Result |
|--------|----------------|-----------------|--------|
| Sales Volume | $500,000.00 | $500,000.00 | Exceeded |
| Transactions | 250 | N/A | Within Limit |

## Policy Citations
- **Statute:** CA Rev. & Tax. Code § 23101

---

## Data Structure
- **data/**: Place your `SALT_Policy.pdf` or `.txt` files here for the RAG system.
- **src/tools/mcp/src/index.ts**: Contains the simulated legacy sales data.

---

