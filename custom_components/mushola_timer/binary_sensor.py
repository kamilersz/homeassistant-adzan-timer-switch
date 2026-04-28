"""Binary sensor - prayer LED active period."""

from datetime import datetime, timedelta
import logging

from homeassistant.components.binary_sensor import BinarySensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from . import DOMAIN
from .const import PRAYERS, CONF_LED_ON_BEFORE, CONF_LED_OFF_AFTER, DEFAULT_LED_ON_BEFORE, DEFAULT_LED_OFF_AFTER

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
):
    data = hass.data[DOMAIN][entry.entry_id]
    coordinator = data["coordinator"]
    led_on_before = data.get("led_on_before", DEFAULT_LED_ON_BEFORE)
    led_off_after = data.get("led_off_after", DEFAULT_LED_OFF_AFTER)

    async_add_entities(
        [MusholaPrayerActiveSensor(coordinator, entry, led_on_before, led_off_after)]
    )


def _parse_time(time_str: str):
    try:
        part = time_str.split("(")[0].strip()
        h, m = map(int, part.split(":"))
        return h, m
    except Exception:
        return None


class MusholaPrayerActiveSensor(CoordinatorEntity, BinarySensorEntity):
    _attr_name = "Mushola Prayer Active"
    _attr_icon = "mdi:led-on"

    def __init__(self, coordinator, entry, led_on_before, led_off_after):
        super().__init__(coordinator)
        self._led_on_before = led_on_before
        self._led_off_after = led_off_after
        self._attr_unique_id = f"{entry.entry_id}_prayer_active"

    @property
    def is_on(self):
        now = datetime.now()
        if not self.coordinator.data:
            return False

        for prayer in PRAYERS:
            raw = self.coordinator.data.get(prayer)
            if not raw:
                continue
            parsed = _parse_time(raw)
            if not parsed:
                continue
            h, m = parsed
            prayer_dt = now.replace(hour=h, minute=m, second=0, microsecond=0)
            led_on = prayer_dt - timedelta(minutes=self._led_on_before)
            led_off = prayer_dt + timedelta(minutes=self._led_off_after)
            if led_on <= now <= led_off:
                return True
        return False

    @property
    def extra_state_attributes(self):
        now = datetime.now()
        active = []
        if self.coordinator.data:
            for prayer in PRAYERS:
                raw = self.coordinator.data.get(prayer)
                if not raw:
                    continue
                parsed = _parse_time(raw)
                if not parsed:
                    continue
                h, m = parsed
                prayer_dt = now.replace(hour=h, minute=m, second=0, microsecond=0)
                led_on = prayer_dt - timedelta(minutes=self._led_on_before)
                led_off = prayer_dt + timedelta(minutes=self._led_off_after)
                if led_on <= now <= led_off:
                    active.append(prayer)
        return {"active_prayers": active}
