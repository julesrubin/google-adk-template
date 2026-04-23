"""Unit tests for the time service — pure Python, no ADK."""

from app.services.time_service import TimeClient


class TestTimeClient:
    def should_return_time_info_dict(self):
        result = TimeClient().get_current_time_info()
        assert set(result.keys()) == {
            "timezone",
            "timestamp",
            "unix_timestamp",
            "formatted",
        }

    def should_default_to_utc(self):
        assert TimeClient().get_current_time_info()["timezone"] == "UTC"

    def should_accept_timezone_name(self):
        result = TimeClient().get_current_time_info("America/New_York")
        assert result["timezone"] == "America/New_York"

    def should_return_integer_unix_timestamp(self):
        assert isinstance(TimeClient().get_current_time_info()["unix_timestamp"], int)
