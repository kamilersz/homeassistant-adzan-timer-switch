"""Mushola Prayer Timer - Data coordinator."""

from datetime import timedelta
import logging

from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import DOMAIN, DEFAULT_CALC_METHOD

_LOGGER = logging.getLogger(__name__)

ALADHAN_URL = "http://api.aladhan.com/v1/timings/{date}"


class MusholaPrayerCoordinator(DataUpdateCoordinator):
    def __init__(self, hass: HomeAssistant, latitude: float, longitude: float):
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=timedelta(hours=6),
        )
        self._latitude = latitude
        self._longitude = longitude
        self._calc_method = DEFAULT_CALC_METHOD
        self._session = async_get_clientsession(hass)

    async def _async_update_data(self):
        from datetime import datetime

        url = ALADHAN_URL.format(date=datetime.now().strftime("%d-%m-%Y"))
        params = {
            "latitude": self._latitude,
            "longitude": self._longitude,
            "method": self._calc_method,
            "school": 0,
        }
        try:
            resp = await self._session.get(url, params=params)
            resp.raise_for_status()
            data = await resp.json()
        except Exception as err:
            raise UpdateFailed(f"Aladhan API error: {err}") from err

        if data.get("code") != 200:
            raise UpdateFailed(f"Aladhan returned code {data.get('code')}")

        return data["data"]["timings"]
