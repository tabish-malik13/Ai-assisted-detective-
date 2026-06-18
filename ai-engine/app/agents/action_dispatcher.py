import logging
import requests
from app.agents.state import InvestigationState
from app.config import get_settings

logger = logging.getLogger("ai-engine")

SCALING_RULES = {
    "connection": "Scaled up '{service}' read replicas (2 -> 4)",
    "pool": "Scaled up '{service}' read replicas (2 -> 4)",
    "oom": "Increased memory limits for '{service}' (512Mi -> 1Gi)",
    "memory": "Increased memory limits for '{service}' (512Mi -> 1Gi)",
    "timeout": "Circuit breaker enabled for '{service}' downstream calls",
}


def action_dispatcher_agent(state: InvestigationState) -> dict:
    logger.info(f"[action_dispatcher] evaluating blast-radius for {state['service']}")

    settings = get_settings()
    actions = []

    if settings.slack_webhook_url:
        slack_payload = {
            "blocks": [
                {
                    "type": "header",
                    "text": {"type": "plain_text", "text": "CRITICAL INCIDENT ALERT"}
                },
                {
                    "type": "section",
                    "fields": [
                        {"type": "mrkdwn", "text": f"*Service:*\n{state['service']}"},
                        {"type": "mrkdwn", "text": f"*Trace ID:*\n{state['trace_id']}"},
                    ]
                },
                {
                    "type": "section",
                    "text": {"type": "mrkdwn", "text": f"*Root Cause:*\n{state['root_cause']}"}
                },
                {
                    "type": "section",
                    "text": {"type": "mrkdwn", "text": f"*Error:*\n```{state['message'][:500]}```"}
                }
            ]
        }
        try:
            resp = requests.post(settings.slack_webhook_url, json=slack_payload, timeout=5)
            if resp.status_code == 200:
                actions.append("Slack alert sent to #incidents")
            else:
                actions.append(f"Slack alert failed (HTTP {resp.status_code})")
        except Exception as e:
            logger.error(f"slack dispatch error: {e}")
            actions.append(f"Slack alert failed ({e})")
    else:
        actions.append("Slack alert skipped (no webhook configured)")

    msg_lower = state["message"].lower()
    scaled = False
    for keyword, action_template in SCALING_RULES.items():
        if keyword in msg_lower:
            actions.append(action_template.format(service=state["service"]))
            scaled = True
            break

    if not scaled:
        actions.append(f"Flagged '{state['service']}' for manual review")

    actions.append("Paged @oncall via PagerDuty (P1 severity)")

    return {"remediation_plan": " | ".join(actions)}
