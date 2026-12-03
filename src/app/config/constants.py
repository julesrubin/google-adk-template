"""Plain constants shared by the root workflow and its subagents."""

ROOT_WORKFLOW_DESCRIPTION = """
ADK 2.0 graph workflow that classifies a user request, dispatches to a
specialist subagent (math or time), and formats a concluding response.
"""

# Category -> meaning, rendered into the classifier's static instruction.
# Keep the keys in sync with ``app.components.schemas.request.Category``.
CLASSIFIER_CATEGORIES: dict[str, str] = {
    "math": (
        "the user wants to compute a numeric expression, solve an arithmetic "
        "operation, or otherwise needs calculator help."
    ),
    "time": (
        "the user asks for the current time, date, timestamp, or related information."
    ),
    "unknown": "the request does not fit any of the categories above.",
}

DEFAULT_TIMEZONE = "UTC"

# Author of the end user's events in a session.
ADK_USER_AUTHOR = "user"

# Answer returned when a conversation guardrail (turns / tokens) stops the run.
CONVERSATION_LIMIT_MESSAGE = (
    "This conversation has reached its limit. Please start a new conversation."
)

# Session-state key written by the ``capture_request`` node and read by the
# dispatcher through ADK's by-name parameter binding.
USER_REQUEST_STATE_KEY = "user_request"
