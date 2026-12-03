"""Error handling with structured exceptions and HTTP status mapping."""

from enum import Enum


class ErrorCode(Enum):
    """Error codes for application exceptions."""

    # 1xxx: input validation / configuration
    GENERIC_ERROR = 1000
    INVALID_INPUT = 1001
    CONFIGURATION_ERROR = 1002
    INSTRUCTION_ERROR = 1003

    # 2xxx: workflow / orchestration (new in ADK 2.0 template)
    WORKFLOW_ERROR = 2001

    # 3xxx: external dependency errors
    TOOL_EXECUTION_ERROR = 3001

    # 4xxx: guardrails (conversation limits)
    MAX_CONVERSATION_TURNS_EXCEEDED = 4001
    MAX_CONVERSATION_TOKENS_EXCEEDED = 4002


HTTP_STATUS_CODES = {
    ErrorCode.GENERIC_ERROR: 500,
    ErrorCode.INVALID_INPUT: 400,
    ErrorCode.CONFIGURATION_ERROR: 500,
    ErrorCode.INSTRUCTION_ERROR: 500,
    ErrorCode.WORKFLOW_ERROR: 500,
    ErrorCode.TOOL_EXECUTION_ERROR: 502,
    ErrorCode.MAX_CONVERSATION_TURNS_EXCEEDED: 429,
    ErrorCode.MAX_CONVERSATION_TOKENS_EXCEEDED: 429,
}


ERROR_MESSAGES = {
    ErrorCode.GENERIC_ERROR: "An unexpected error occurred",
    ErrorCode.INVALID_INPUT: "Invalid input provided",
    ErrorCode.CONFIGURATION_ERROR: "Configuration error",
    ErrorCode.INSTRUCTION_ERROR: "Instruction loading or rendering failed",
    ErrorCode.WORKFLOW_ERROR: "Workflow orchestration failed",
    ErrorCode.TOOL_EXECUTION_ERROR: "Tool execution failed",
    ErrorCode.MAX_CONVERSATION_TURNS_EXCEEDED: "Conversation turn limit reached",
    ErrorCode.MAX_CONVERSATION_TOKENS_EXCEEDED: "Conversation token limit reached",
}


class AppError(Exception):
    """Base application error with automatic HTTP status mapping."""

    def __init__(
        self,
        error_code: ErrorCode,
        message: str | None = None,
        details: dict | None = None,
    ):
        self.error_code = error_code
        self.status_code = HTTP_STATUS_CODES.get(error_code, 500)
        self.message = message or ERROR_MESSAGES.get(error_code, "An error occurred")
        self.details = details or {}
        super().__init__(self.message)

    def __str__(self):
        detail_str = f", details={self.details}" if self.details else ""
        return f"[{self.error_code.name}] {self.message}{detail_str}"

    def to_dict(self):
        return {
            "error_code": self.error_code.name,
            "message": self.message,
            "status_code": self.status_code,
            "details": self.details,
        }


class InvalidInputError(AppError):
    def __init__(self, message: str | None = None, details: dict | None = None):
        super().__init__(ErrorCode.INVALID_INPUT, message, details)


class ConfigurationError(AppError):
    def __init__(self, message: str | None = None, details: dict | None = None):
        super().__init__(ErrorCode.CONFIGURATION_ERROR, message, details)


class InstructionError(AppError):
    def __init__(self, message: str | None = None, details: dict | None = None):
        super().__init__(ErrorCode.INSTRUCTION_ERROR, message, details)


class WorkflowError(AppError):
    """Raised when an ADK 2.0 workflow fails to orchestrate correctly."""

    def __init__(self, message: str | None = None, details: dict | None = None):
        super().__init__(ErrorCode.WORKFLOW_ERROR, message, details)


class ToolExecutionError(AppError):
    def __init__(self, message: str | None = None, details: dict | None = None):
        super().__init__(ErrorCode.TOOL_EXECUTION_ERROR, message, details)
