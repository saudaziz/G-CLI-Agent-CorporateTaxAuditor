import azure.functions as func
import json
import logging
from src.agents.orchestrator import NexusOrchestrator

app = func.FunctionApp(http_auth_level=func.AuthLevel.ANONYMOUS)

@app.route(route="audit_task")
async def audit_task(req: func.HttpRequest) -> func.HttpResponse:
    logging.info('Nexus Audit Task triggered.')

    try:
        req_body = req.get_json()
    except ValueError:
        return func.HttpResponse(
             "Please pass a JSON body with 'zip_code' and 'state'.",
             status_code=400
        )

    zip_code = req_body.get('zip_code')
    state = req_body.get('state')

    if zip_code and state:
        orchestrator = NexusOrchestrator()
        report = await orchestrator.run_audit(zip_code, state)
        
        return func.HttpResponse(
            json.dumps({
                "message": "Audit completed successfully",
                "report_md": report.report_md,
                "is_nexus_triggered": report.determination.is_nexus_triggered
            }, indent=2),
            mimetype="application/json",
            status_code=200
        )
    else:
        return func.HttpResponse(
             "Please pass 'zip_code' and 'state' in the request body.",
             status_code=400
        )
