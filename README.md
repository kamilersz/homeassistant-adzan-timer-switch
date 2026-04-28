![github](https://github.com/user-attachments/assets/2e1c97c0-6b48-4953-8a32-38f1e9a4d052)

[![GitHub Repo stars](https://img.shields.io/github/stars/kamilersz/homeassistant-adzan-timer-switch?style=social)](https://github.com/kamilersz/homeassistant-adzan-timer-switch/stargazers)
[![hacs_badge](https://img.shields.io/badge/HACS-Default-41BDF5.svg)](https://github.com/hacs/default)
[![hacs_badge](https://img.shields.io/badge/HACS-Integration-41BDF5.svg)](https://github.com/hacs/integration)
[![GitHub Release](https://img.shields.io/github/release/kamilersz/homeassistant-adzan-timer-switch.svg)](https://github.com/kamilersz/homeassistant-adzan-timer-switch/releases/)

Assalamu'alaikum

**Adzan Timer Switch** is a Home Assistant custom integration that automatically controls a switch (e.g. Tuya LED) based on Islamic prayer times.
It fetches prayer schedules from the [Aladhan API](https://aladhan.com) using the **Kemenag** (Indonesia's Ministry of Religious Affairs) calculation method and toggles your switch ON/OFF around each adzan time.

Designed for **mushola / masjid LED sign timers**, but works with any Home Assistant switch entity.

## Features

- Automatic prayer time retrieval from Aladhan API (Kemenag calculation method)
- Switch turns **ON** N minutes before adzan, **OFF** N minutes after adzan (configurable)
- Prayer times refresh every 6 hours and reschedule daily at midnight
- Individual sensor entities for each prayer time (Fajr, Dhuhr, Asr, Maghrib, Isha)
- `sensor.mushola_next_prayer` — shows next upcoming prayer with all times as attributes
- `binary_sensor.mushola_prayer_active` — ON during active LED periods
- Reload service to manually refetch and reschedule
- Latitude/longitude defaults to your HA config location

## Installation

### With HACS

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=kamilersz&repository=homeassistant-adzan-timer-switch&category=integration)

> [!TIP]
> If you are unable to use the button above, manually search for **Adzan Timer Switch** in HACS.

### Manual

1. Copy the `mushola_timer` directory from `custom_components` into your Home Assistant's `custom_components` directory.
2. Restart Home Assistant
3. Follow the **Setup** section below

> [!WARNING]
> If installing manually, you will need to subscribe to releases from this repository to be alerted about updates.

## Setup

[![Open your Home Assistant instance and start setting up a new integration.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=mushola_timer)

> [!TIP]
> If you are unable to use the button above:
> 1. Go to **Settings → Devices & Services**
> 2. Click **+ ADD INTEGRATION**
> 3. Search for **Adzan Timer Switch**
> 4. Enter your switch entity ID (e.g. `switch.led_mushola_switch_1`) and adjust timings

### Configuration

| Field | Default | Description |
|-------|---------|-------------|
| Switch entity | *required* | HA entity ID of your switch (e.g. `switch.led_mushola_switch_1`) |
| LED ON before adzan | `5` | Minutes before adzan to turn switch ON |
| LED OFF after adzan | `15` | Minutes after adzan to turn switch OFF |
| Latitude | HA config | Latitude for prayer calculation |
| Longitude | HA config | Longitude for prayer calculation |

## Entities

| Entity | Type | Description |
|--------|------|-------------|
| `sensor.mushola_next_prayer` | Sensor | Next upcoming prayer name, attributes contain all prayer times + LED schedules |
| `sensor.mushola_fajr` | Sensor | Fajr prayer time |
| `sensor.mushola_dhuhr` | Sensor | Dhuhr prayer time |
| `sensor.mushola_asr` | Sensor | Asr prayer time |
| `sensor.mushola_maghrib` | Sensor | Maghrib prayer time |
| `sensor.mushola_isha` | Sensor | Isha prayer time |
| `binary_sensor.mushola_prayer_active` | Binary Sensor | ON when within an active LED period |

## Services

### `mushola_timer.reload`

Refetch prayer times from the API and reschedule all LED timers.

```yaml
service: mushola_timer.reload
```

## Debug Logging

To see scheduled timer logs, add this to your `configuration.yaml`:

```yaml
logger:
  default: warning
  logs:
    custom_components.mushola_timer: info
```

## Prerequisites

- Your Tuya (or other) switch must already be added to Home Assistant
- Internet access for the Aladhan API

## Disclaimer

Prayer time data provided by [Aladhan API](https://aladhan.com) using Kemenag (Indonesia) calculation method.

## License

MIT License - see [LICENSE](LICENSE)
