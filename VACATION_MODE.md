# Mode Vacances (Vacation Mode) - v1.2.0

## Overview

The vacation mode feature allows remote management of heating during periods of absence. This implementation provides read-only display (Phase 1) of vacation days configured on the boiler, with infrastructure for future write operations (Phases 2 & 3).

## Features

### Phase 1: Read-Only Display (v1.2.0 - Current)
- Display number of configured vacation days (Modbus Register 13)
- Automatic MQTT publishing to `vacation/days` topic
- Home Assistant sensor integration
- Displays value in days (0-99)

### Phase 2: Write Support (Future)
- Number entity to modify vacation days via Home Assistant
- MQTT command handler: `vacation/days/set`
- Modbus write operations to Register 13
- Validation: 0-99 day range

### Phase 3: Automated Vacation Switch (Future)
- Switch entity for ON/OFF vacation mode activation
- Automatic zone mode changes to ANTIGEL when activated
- Restoration of previous modes when deactivated
- Real-time synchronization with boiler state

## Technical Details

### Modbus Register 13: NB_JOUR_ANTIGEL
- **Address**: 13
- **Type**: Unsigned integer
- **Range**: 0-99 days
- **Function**: Stores number of frost-protection days
- **Notes**: Used by boiler to automatically apply ANTIGEL zone mode after configured period

### MQTT Topics

| Topic | Type | Access | Description |
|-------|------|--------|-------------|
| `diematic/vacation/days` | Sensor | Read | Current vacation days configured |
| `diematic/vacation/days/set` | Command | Write | (Future) Set vacation days |
| `diematic/vacation/active` | Switch | Read/Write | (Future) Activate/deactivate vacation mode |

### Zone Modes (Related)

Vacation mode interacts with zone modes via bit-masked Register 17 (Zone A) and Register 38 (Zone C):

| Mode | Bits | Decimal | Description |
|------|------|---------|-------------|
| AUTO | 0x08 | 8 | Automatic mode (default) |
| ANTIGEL | 0x20 | 32 | Frost protection only |
| TEMP JOUR | 0x24 | 36 | Day temperature mode |
| PERM JOUR | 0x2C | 44 | Permanent day mode |
| TEMP NUIT | 0x22 | 34 | Night temperature mode |
| PERM NUIT | 0x2A | 42 | Permanent night mode |

## Home Assistant Integration

### v1.2.0 Available Entities

**Sensor: Vacation Days (Read-Only)**
```yaml
entity_id: sensor.diematic_vacation_days
friendly_name: "Mode Vacances (jours)"
icon: mdi:calendar-clock
state: "15"  # Number of days
attributes:
  unit_of_measurement: "jours"
```

**Number: Set Vacation Days (Placeholder)**
```yaml
entity_id: number.diematic_vacation_days_set
friendly_name: "Nombre de jours vacances"
icon: mdi:numeric
min: 0
max: 99
step: 1
state: "0"  # Read from register 13
attributes:
  unit_of_measurement: "jours"
```

**Switch: Vacation Mode (Placeholder)**
```yaml
entity_id: switch.diematic_vacation_mode
friendly_name: "Activation Mode Vacances"
icon: mdi:beach
state: "off"  # Tracks boiler state
```

## Usage

### Display Vacation Days

In Home Assistant UI:
1. Navigate to Entities
2. Search for "Mode Vacances"
3. View current vacation days setting

### In Automations/Scripts

```yaml
# Example: Automation to monitor vacation mode
automation:
  - alias: "Vacation Mode Monitor"
    trigger:
      entity_id: sensor.diematic_vacation_days
      platform: state
    action:
      service: persistent_notification.create
      data_template:
        message: "Vacation days changed to {{ states('sensor.diematic_vacation_days') }}"
        title: "Diematic Alert"
```

### In Templates

```jinja2
{# Display vacation status #}
{% if states('sensor.diematic_vacation_days') | int > 0 %}
  Vacation: {{ states('sensor.diematic_vacation_days') }} days
{% else %}
  Vacation: Inactive
{% endif %}
```

## Implementation Details

### Reading Vacation Days (v1.2.0)

**Diematic.py** (lines ~497)
```python
# Read vacation days from Register 13
self.vacationDays = self.registers[DDREGISTER.NB_JOUR_ANTIGEL]
```

**Diematic32MQTT.py** (lines ~82-83)
```python
# Publish to MQTT
buffer.update('vacation/days', intValue(self.vacationDays))
buffer.update('vacation/active', 'ON' if self.vacationMode else 'OFF')
```

### MQTT Sensor Declaration (v1.2.0)

**Diematic32MQTT.py** (lines ~150-152)
```python
hassio.addSensor('vacation_days', "Mode Vacances (jours)", None, 'vacation/days', None, "jours")
hassio.addNumber('vacation_days_set', "Nombre de jours vacances", 'vacation/days', 'vacation/days/set', 0, 99, 1, "jours")
hassio.addSwitch('vacation_mode', "Activation Mode Vacances", 'vacation/active', 'vacation/active/set', 'OFF', 'ON')
```

### Message Handlers (Future)

**vacationDaysSet()** - Handles `vacation/days/set` commands
```python
def vacationDaysSet(client, userdata, message):
    days = int(message.payload.decode())
    if 0 <= days <= 99:
        diematic.writeRegister(DDREGISTER.NB_JOUR_ANTIGEL, days)
```

**vacationModeSet()** - Handles `vacation/active/set` commands
```python
def vacationModeSet(client, userdata, message):
    if message.payload.decode().upper() == 'ON':
        # Set all zones to ANTIGEL mode
        # Store current modes for restoration
    else:
        # Restore previous zone modes
```

## Troubleshooting

### Entity Shows "Unknown" or "Unavailable"

**Check Register 13 is Published**
```bash
mosquitto_sub -h localhost -t "diematic/vacation/days"
```

**Verify Modbus Connection**
- Confirm boiler is responding on Modbus
- Check addon logs: `ha logs diematic_solar`

**Check MQTT Discovery**
- Restart Home Assistant after addon update
- Clear MQTT discovery cache if needed

### Vacation Days Not Updating

**Add Debug Logging**
In `conf/logging.conf`, set `diematic32mqtt` to `DEBUG`:
```ini
[logger_diematic32mqtt]
level = DEBUG
```

**Check Modbus Register 13 Read**
```
grep "NB_JOUR_ANTIGEL\|vacationDays" ha_logs.txt
```

### Writing Days Not Working (Phase 2+)

- Verify MQTT topic subscription: `diematic/vacation/days/set`
- Check payload format: integer 0-99 as bytes
- Confirm Modbus write permissions on boiler

## Testing

### Unit Tests

```bash
cd /workspaces/Diematic_solar
python3 -m pytest tests/ -v -k "vacation" 2>/dev/null || python3 -m unittest discover tests/ -v 2>/dev/null
```

### MQTT Testing

```bash
# Monitor all vacation topics
mosquitto_sub -h localhost -t "diematic/vacation/#" -v

# Test setting vacation days (after Phase 2 implementation)
mosquitto_pub -h localhost -t "diematic/vacation/days/set" -m "14"

# Test vacation mode (after Phase 3 implementation)
mosquitto_pub -h localhost -t "diematic/vacation/active/set" -m "ON"
```

### Home Assistant Service Testing

```yaml
# In Developer Tools > Services
service: mqtt.publish
data:
  topic: diematic/vacation/days/set
  payload: "21"
```

## Related Features

- **Zone Modes**: ANTIGEL mode defined in zone mode selection (zoneA/mode, zoneC/mode)
- **Temperature Settings**: Zone target temperatures (antiiceTemp) work in conjunction with ANTIGEL mode
- **Frost Protection**: Core use case is preventing pipe freezing during extended absence

## Future Enhancements

1. **Vacation Calendar Integration**
   - Google Calendar support for automatic vacation period detection
   - Automatic switch-on/off at vacation start/end dates

2. **Smart Vacation Activation**
   - Climate entity representing vacation mode
   - Integration with other Home Assistant climate controls

3. **Historical Tracking**
   - Log vacation periods for analysis
   - Display energy savings during vacation mode

4. **Multi-Zone Support**
   - Separate vacation scheduling for Zone A, Zone C
   - Different ANTIGEL temperatures per zone

## References

- **Modbus Specification**: See `docs/Diematic_Modbus_Reference.pdf`
- **Zone Mode Reference**: See `docs/Mode_Zones_Reference.xlsx`
- **Register Map**: See [src/Diematic.py](src/Diematic.py) lines 10-72 (DDREGISTER enum)
- **Home Assistant Climate Entity**: https://www.home-assistant.io/integrations/climate.mqtt/
- **Home Assistant Number Entity**: https://www.home-assistant.io/integrations/number.mqtt/

## Changelog

### v1.2.0 (Current)
- Added Phase 1: Read-only vacation days display
- Added `vacation/days` MQTT topic publishing
- Added Home Assistant sensor `vacation_days`
- Added placeholder number entity `vacation_days_set` (write support in Phase 2)
- Added placeholder switch entity `vacation_mode` (automation in Phase 3)
- Updated Diematic.py with `vacationDays` attribute
- Updated Diematic32MQTT.py with vacation publishing and message handlers
- Updated config.yaml version to 1.2.0

### v1.1.0
- Added solar power reading (Register 471)
- Added data clarity mappings (boiler types, error codes)
- Removed Zone B from dashboard and MQTT

### v1.0.18
- Initial release with basic Modbus integration
