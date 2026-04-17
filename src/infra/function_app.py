import azure.functions as func
import json
import logging
from src.agents.orchestrator import NexusOrchestrator
from src.logic.env import settings

logger = logging.getLogger(__name__)
app = func.FunctionApp(http_auth_level=func.AuthLevel.ANONYMOUS)


def _json_response(body: dict, status_code: int = 200) -> func.HttpResponse:
    return func.HttpResponse(
        json.dumps(body, indent=2),
        mimetype="application/json",
        status_code=status_code
    )


def _authenticate_request(req: func.HttpRequest) -> None:
    api_key = settings.FUNCTION_API_KEY
    if not api_key:
        return

    header_key = req.headers.get("x-api-key") or req.headers.get("Authorization", "")
    if header_key.startswith("Bearer "):
        header_key = header_key[len("Bearer "):].strip()

    if header_key != api_key:
        logger.warning("Unauthorized function request.")
        raise PermissionError("Unauthorized request")


@app.route(route="audit_task")
async def audit_task(req: func.HttpRequest) -> func.HttpResponse:
    logger.info("Nexus Audit Task triggered.")

    if req.method != "POST":
        return _json_response({"error": "Method not allowed. Use POST."}, status_code=405)

    try:
        _authenticate_request(req)
    except PermissionError as exc:
        return _json_response({"error": str(exc)}, status_code=401)

    try:
        req_body = req.get_json()
    except ValueError:
        return _json_response({"error": "Invalid JSON payload. Provide zip_code and state."}, status_code=400)

    zip_code = req_body.get("zip_code")
    state = req_body.get("state")

    if not zip_code or not state:
        return _json_response({"error": "Missing required fields: zip_code and state."}, status_code=400)

    orchestrator = NexusOrchestrator()
    report = await orchestrator.run_audit(zip_code, state)

    return _json_response({
        "message": "Audit completed successfully",
        "report_md": report.report_md,
        "is_nexus_triggered": report.determination.is_nexus_triggered
    }, status_code=200)
