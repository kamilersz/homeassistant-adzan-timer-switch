"""Mushola Prayer Timer integration."""

from datetime import datetime, timedelta
import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_LATITUDE, CONF_LONGITUDE
from homeassistant.core import HomeAssistant, callback, ServiceCall
from homeassistant.helpers.event import async_track_time_change, async_call_later

from .const import (
    DOMAIN,
    CONF_SWITCH_ENTITY,
    CONF_LED_ON_BEFORE,
    CONF_LED_OFF_AFTER,
    PRAYERS,
    DEFAULT_LED_ON_BEFORE,
    DEFAULT_LED_OFF_AFTER,
)
from .coordinator import MusholaPrayerCoordinator

_LOGGER = logging.getLogger(__name__)

PLATFORMS = ["sensor", "binary_sensor"]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    hass.data.setdefault(DOMAIN, {})

    latitude = entry.data.get(CONF_LATITUDE, hass.config.latitude)
    longitude = entry.data.get(CONF_LONGITUDE, hass.config.longitude)

    coordinator = MusholaPrayerCoordinator(hass, latitude, longitude)
    await coordinator.async_config_entry_first_refresh()

    switch_entity = entry.data[CONF_SWITCH_ENTITY]
    led_on_before = entry.data.get(CONF_LED_ON_BEFORE, DEFAULT_LED_ON_BEFORE)
    led_off_after = entry.data.get(CONF_LED_OFF_AFTER, DEFAULT_LED_OFF_AFTER)

    mushola_data = {
        "coordinator": coordinator,
        "switch_entity": switch_entity,
        "led_on_before": led_on_before,
        "led_off_after": led_off_after,
        "timers": [],
    }
    hass.data[DOMAIN][entry.entry_id] = mushola_data

    _schedule_timers(hass, entry, mushola_data)

    entry.async_on_unload(
        async_track_time_change(
            hass,
            lambda now: _midnight_reschedule(hass, now),
            hour=0,
            minute=1,
            second=0,
        )
    )

    async def _handle_reload(call: ServiceCall):
        await coordinator.async_request_refresh()
        _schedule_timers(hass, entry, mushola_data)
        _LOGGER.info("Prayer schedule reloaded")

    hass.services.async_register(DOMAIN, "reload", _handle_reload)

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)

    data = hass.data[DOMAIN].pop(entry.entry_id, {})
    for cancel_fn in data.get("timers", []):
        cancel_fn()

    hass.services.async_remove(DOMAIN, "reload")

    return unload_ok


def _parse_time(time_str: str):
    try:
        part = time_str.split("(")[0].strip()
        h, m = map(int, part.split(":"))
        return h, m
    except Exception:
        return None


def _schedule_timers(hass: HomeAssistant, entry: ConfigEntry, data: dict):
    for cancel_fn in data.get("timers", []):
        cancel_fn()
    data["timers"] = []

    coordinator = data["coordinator"]
    timings = coordinator.data
    if not timings:
        return

    switch_entity = data["switch_entity"]
    led_on_before = data["led_on_before"]
    led_off_after = data["led_off_after"]
    now = datetime.now()

    for prayer in PRAYERS:
        raw = timings.get(prayer)
        if not raw:
            continue
        parsed = _parse_time(raw)
        if not parsed:
            continue

        h, m = parsed
        prayer_dt = now.replace(hour=h, minute=m, second=0, microsecond=0)
        led_on_dt = prayer_dt - timedelta(minutes=led_on_before)
        led_off_dt = prayer_dt + timedelta(minutes=led_off_after)

        if led_on_dt > now:
            delay = (led_on_dt - now).total_seconds()
            cancel_fn = async_call_later(
                hass, delay, _make_turn_callback(hass, switch_entity, True, prayer)
            )
            data["timers"].append(cancel_fn)
            _LOGGER.info("%s: LED ON scheduled at %s", prayer, led_on_dt.strftime("%H:%M"))

        if led_off_dt > now:
            delay = (led_off_dt - now).total_seconds()
            cancel_fn = async_call_later(
                hass, delay, _make_turn_callback(hass, switch_entity, False, prayer)
            )
            data["timers"].append(cancel_fn)
            _LOGGER.info("%s: LED OFF scheduled at %s", prayer, led_off_dt.strftime("%H:%M"))


@callback
def _make_turn_callback(hass, entity_id, turn_on: bool, prayer: str):
    async def _callback(_now):
        service = "turn_on" if turn_on else "turn_off"
        action = "ON" if turn_on else "OFF"
        _LOGGER.info("Turning %s %s (%s)", action, entity_id, prayer)
        await hass.services.async_call("switch", service, {"entity_id": entity_id})
    return _callback


@callback
def _midnight_reschedule(hass, now):
    for entry_id, data in hass.data.get(DOMAIN, {}).items():
        entry = hass.config_entries.async_get_entry(entry_id)
        if entry:
            hass.async_create_task(_refresh_and_reschedule(hass, entry, data))


async def _refresh_and_reschedule(hass, entry, data):
    await data["coordinator"].async_request_refresh()
    _schedule_timers(hass, entry, data)
