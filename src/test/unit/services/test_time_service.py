"""Unit tests for the time service — pure Python, no ADK."""

import pytest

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

    def should_convert_to_the_requested_timezone(self):
        paris = TimeClient().get_current_time_info("Europe/Paris")
        utc = TimeClient().get_current_time_info("UTC")
        # Same instant, different wall clock: Paris is UTC+1 or UTC+2.
        assert abs(paris["unix_timestamp"] - utc["unix_timestamp"]) <= 1
        assert paris["timestamp"].endswith(("+01:00", "+02:00"))
        assert utc["timestamp"].endswith("+00:00")

    def should_label_the_formatted_time_with_the_zone_abbreviation(self):
        assert TimeClient().get_current_time_info("UTC")["formatted"].endswith("UTC")
        formatted = TimeClient().get_current_time_info("Europe/Paris")["formatted"]
        assert formatted.endswith(("CET", "CEST"))

    def should_reject_unknown_timezones(self):
        with pytest.raises(ValueError, match="Unknown timezone"):
            TimeClient().get_current_time_info("Mars/Olympus")

    def should_reject_malformed_timezones(self):
        with pytest.raises(ValueError):
            TimeClient().get_current_time_info("../etc/passwd")
