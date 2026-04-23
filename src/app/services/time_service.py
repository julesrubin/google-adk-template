"""Time service — pure Python, no ADK imports."""

import logging
from datetime import datetime
from datetime import timezone as dt_timezone

logger = logging.getLogger(__name__)


class TimeClient:
    """Business logic for time-related queries."""

    def get_current_time_info(self, timezone_name: str | None = None) -> dict:
        """Return UTC time with a timezone label.

        A real implementation would use ``zoneinfo`` for proper conversion;
        kept simple here to keep the architecture pattern in focus.
        """
        logger.debug(f"Getting current time for timezone: {timezone_name or 'UTC'}")

        now = datetime.now(dt_timezone.utc)

        return {
            "timezone": timezone_name or "UTC",
            "timestamp": now.isoformat(),
            "unix_timestamp": int(now.timestamp()),
            "formatted": now.strftime("%Y-%m-%d %H:%M:%S %Z"),
        }


time_client = TimeClient()
