"""Tests for the error hierarchy."""

from app.utils.error import (
    AppError,
    ConfigurationError,
    ErrorCode,
    InstructionError,
    InvalidInputError,
    ToolExecutionError,
    WorkflowError,
)


class TestAppError:
    def should_map_tool_error_to_502(self):
        err = ToolExecutionError("oops")
        assert err.status_code == 502

    def should_map_invalid_input_to_400(self):
        assert InvalidInputError("bad").status_code == 400

    def should_map_config_error_to_500(self):
        assert ConfigurationError("bad").status_code == 500

    def should_map_instruction_error_to_500(self):
        assert InstructionError("bad").status_code == 500

    def should_map_workflow_error_to_500(self):
        assert WorkflowError("bad").status_code == 500


class TestErrorSerialisation:
    def should_produce_dict(self):
        err = AppError(ErrorCode.GENERIC_ERROR, "boom", details={"k": "v"})
        d = err.to_dict()
        assert d["error_code"] == "GENERIC_ERROR"
        assert d["message"] == "boom"
        assert d["details"] == {"k": "v"}


class TestWorkflowErrorCode:
    def should_exist_in_enum(self):
        assert ErrorCode.WORKFLOW_ERROR.value == 2001
