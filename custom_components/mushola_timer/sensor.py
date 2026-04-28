"""Prayer time sensor platform."""

from datetime import datetime, timedelta
import logging

from homeassistant.components.sensor import SensorEntity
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
        [
            MusholaPrayerSensor(coordinator, entry, led_on_before, led_off_after),
            *(
                PrayerTimeSensor(coordinator, entry, prayer)
                for prayer in PRAYERS
            ),
        ]
    )


def _parse_time(time_str: str):
    try:
        part = time_str.split("(")[0].strip()
        h, m = map(int, part.split(":"))
        return h, m
    except Exception:
        return None


class MusholaPrayerSensor(CoordinatorEntity, SensorEntity):
    _attr_icon = "mdi:mosque"
    _attr_name = "Mushola Next Prayer"

    def __init__(self, coordinator, entry, led_on_before, led_off_after):
        super().__init__(coordinator)
        self._entry = entry
        self._led_on_before = led_on_before
        self._led_off_after = led_off_after
        self._attr_unique_id = f"{entry.entry_id}_next_prayer"

    @property
    def native_value(self):
        now = datetime.now()
        for prayer in PRAYERS:
            raw = self.coordinator.data.get(prayer) if self.coordinator.data else None
            if not raw:
                continue
            parsed = _parse_time(raw)
            if not parsed:
                continue
            h, m = parsed
            if now.replace(hour=h, minute=m, second=0, microsecond=0) > now:
                return prayer
        return "All passed"

    @property
    def extra_state_attributes(self):
        attrs = {
            "led_on_before_adzan": self._led_on_before,
            "led_off_after_adzan": self._led_off_after,
        }
        now = datetime.now()
        for prayer in PRAYERS:
            raw = self.coordinator.data.get(prayer) if self.coordinator.data else None
            if not raw:
                continue
            parsed = _parse_time(raw)
            if not parsed:
                continue
            h, m = parsed
            time_part = f"{h:02d}:{m:02d}"
            attrs[prayer.lower()] = time_part
            prayer_dt = now.replace(hour=h, minute=m, second=0, microsecond=0)
            led_on = prayer_dt - timedelta(minutes=self._led_on_before)
            led_off = prayer_dt + timedelta(minutes=self._led_off_after)
            attrs[f"{prayer.lower()}_led_on"] = led_on.strftime("%H:%M")
            attrs[f"{prayer.lower()}_led_off"] = led_off.strftime("%H:%M")
        return attrs


class PrayerTimeSensor(CoordinatorEntity, SensorEntity):
    _attr_icon = "mdi:clock-outline"

    def __init__(self, coordinator, entry, prayer):
        super().__init__(coordinator)
        self._prayer = prayer
        self._attr_name = f"Mushola {prayer}"
        self._attr_unique_id = f"{entry.entry_id}_{prayer.lower()}"

    @property
    def native_value(self):
        raw = self.coordinator.data.get(self._prayer) if self.coordinator.data else None
        if not raw:
            return None
        parsed = _parse_time(raw)
        if not parsed:
            return None
        return f"{parsed[0]:02d}:{parsed[1]:02d}"

    @property
    def extra_state_attributes(self):
        raw = self.coordinator.data.get(self._prayer) if self.coordinator.data else None
        return {"raw": raw} if raw else {}
