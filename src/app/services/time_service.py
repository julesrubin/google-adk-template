"""Time service — pure Python, no ADK imports."""

import logging
from datetime import datetime
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from app.config.constants import DEFAULT_TIMEZONE

logger = logging.getLogger(__name__)


class TimeClient:
    """Business logic for time-related queries."""

    def get_current_time_info(self, timezone_name: str | None = None) -> dict:
        """Return the current time in an IANA timezone (UTC by default).

        Args:
            timezone_name: IANA name such as ``"Europe/Paris"``.

        Raises:
            ValueError: If the timezone name is not a known IANA zone.
        """
        name = timezone_name or DEFAULT_TIMEZONE
        logger.debug(f"Getting current time for timezone: {name}")

        try:
            zone = ZoneInfo(name)
        except (ZoneInfoNotFoundError, ValueError) as e:
            raise ValueError(
                f"Unknown timezone '{name}'. Use an IANA name such as 'Europe/Paris'."
            ) from e

        now = datetime.now(zone)

        return {
            "timezone": name,
            "timestamp": now.isoformat(),
            "unix_timestamp": int(now.timestamp()),
            "formatted": now.strftime("%Y-%m-%d %H:%M:%S %Z"),
        }


time_client = TimeClient()
