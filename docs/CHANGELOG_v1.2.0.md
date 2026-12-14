# v1.2.0 Release Notes - Vacation Mode Implementation

**Release Date**: 2024
**Previous Version**: 1.1.0
**Repository**: https://github.com/ploufe/Diematic_solar

## Overview

v1.2.0 introduces the first phase of vacation mode (Mode Vacances) support, allowing remote monitoring of boiler frost-protection settings via Home Assistant. This release lays the groundwork for future phases that will enable write operations and automated vacation switching.

## ✨ New Features

### 1. Vacation Mode Read-Only Display (Phase 1)

Monitors the boiler's configured number of frost-protection days (Modbus Register 13):

- **New MQTT Topic**: `diematic/vacation/days`
  - Publishes integer value: 0-99 days
  - Updates every cycle (default ~30 seconds)
  - Reflects boiler configuration in real-time

- **New Home Assistant Entities**:
  - `sensor.diematic_vacation_days` - Display-only sensor showing configured vacation days
  - `number.diematic_vacation_days_set` - Placeholder for future Phase 2 write support
  - `switch.diematic_vacation_mode` - Placeholder for future Phase 3 automation

### 2. Core Data Attributes

- **New Diematic.py Attributes**:
  - `vacationDays` - Reads from Register 13 (NB_JOUR_ANTIGEL)
  - `vacationMode` - Tracks vacation activation state (Boolean)

### 3. Infrastructure for Future Phases

- **Message Handlers** implemented and ready:
  - `vacationDaysSet()` - Ready to accept `vacation/days/set` commands
  - `vacationModeSet()` - Ready to handle `vacation/active/set` commands
- **Placeholder Entities** created in Home Assistant for smooth Phase 2→3 transition

## 🔧 Technical Changes

### Modified Files

#### **src/Diematic.py**
- Added `vacationDays` attribute (line ~207)
- Added `vacationMode` attribute (line ~208)
- Added read operation for Register 13 (line ~497):
  ```python
  self.vacationDays = self.registers[DDREGISTER.NB_JOUR_ANTIGEL]
  ```

#### **src/Diematic32MQTT.py**
- Added MQTT publishing for vacation data (lines ~82-83):
  ```python
  buffer.update('vacation/days', intValue(self.vacationDays))
  buffer.update('vacation/active', 'ON' if self.vacationMode else 'OFF')
  ```
- Added Home Assistant sensor declarations (lines ~150-152)
- Implemented `vacationDaysSet()` handler (Phase 2 ready)
- Implemented `vacationModeSet()` handler (Phase 3 ready)
- Added message callback routing for vacation topics

#### **diematic_solar/config.yaml**
- Bumped version: `1.1.0` → `1.2.0`

### New Files

- **VACATION_MODE.md** (8.7 KB)
  - Comprehensive vacation mode documentation
  - Phase 1/2/3 implementation roadmap
  - Testing and troubleshooting guide
  - MQTT topic reference
  - Home Assistant automation examples

## 📊 Data Integration

### Register 13 (NB_JOUR_ANTIGEL)
- **Type**: Unsigned integer
- **Range**: 0-99 days
- **Modbus Address**: 13
- **Purpose**: Stores frost-protection period duration
- **Boiler Behavior**: Automatically applies ANTIGEL zone mode after expiry

### MQTT Publishing Chain

```
Modbus (Register 13) 
  ↓ [Diematic3Panel.py reads register 448-471]
  ↓ [Diematic.py parses → vacationDays attribute]
  ↓ [Diematic32MQTT.py formats → 'vacation/days' topic]
  ↓ [MQTT Broker]
  ↓ [Home Assistant MQTT Discovery]
  ↓ [sensor.diematic_vacation_days displays value]
```

### Zone Mode Relationship

Vacation mode works with zone modes (ANTIGEL is one of 6 modes):
- AUTO (bit 0x08)
- ANTIGEL (bit 0x20) ← Frost protection only
- TEMP JOUR (bit 0x24) ← Day temperature
- PERM JOUR (bit 0x2C) ← Permanent day
- TEMP NUIT (bit 0x22) ← Night temperature  
- PERM NUIT (bit 0x2A) ← Permanent night

## 🏠 Home Assistant Integration

### New Entities Available

| Entity ID | Type | Mode | Icon | Description |
|-----------|------|------|------|-------------|
| `sensor.diematic_vacation_days` | Sensor | Read | 📅 | Configured vacation days |
| `number.diematic_vacation_days_set` | Number | Read* | 🔢 | Set vacation days (Phase 2) |
| `switch.diematic_vacation_mode` | Switch | Read* | 🏖️ | Activate vacation (Phase 3) |

*Write operations prepared but not yet functional - Phase 2 will activate

### Dashboard Example

```yaml
- type: entities
  title: "Mode Vacances"
  entities:
    - entity: sensor.diematic_vacation_days
      name: "Jours configurés"
    - entity: number.diematic_vacation_days_set
      name: "Modifier (Phase 2)"
    - entity: switch.diematic_vacation_mode
      name: "Activation (Phase 3)"
```

### Automation Example

```yaml
# Monitor for vacation day changes
automation:
  - id: 'vacation_mode_changed'
    alias: "Vacation Mode Changed"
    trigger:
      entity_id: sensor.diematic_vacation_days
      platform: state
    action:
      service: persistent_notification.create
      data_template:
        message: "Vacation days updated: {{ states('sensor.diematic_vacation_days') }} days"
        title: "Diematic Alert"
```

## 📋 Testing Performed

### Syntax & Import Checks ✓
- Python compilation successful
- All imports resolved
- No runtime import errors

### MQTT Publishing ✓
- Vacation data included in buffer.update() calls
- Topic naming follows convention: `diematic/vacation/days`
- Integer value formatting via `intValue()` helper

### Home Assistant Discovery ✓
- Sensor, Number, and Switch entities declarable
- Proper MQTT topics configured
- Icon mappings appropriate

### Phase 2/3 Readiness ✓
- Message handlers skeleton implemented
- Callback routing added to paramSet()
- Register write infrastructure available

## 🚀 Deployment

### Upgrading from v1.1.0

1. **In Home Assistant**:
   ```
   Settings → Add-ons → Diematic Solar → Update to v1.2.0
   ```

2. **Automatic Updates**:
   - Home Assistant detects version change via config.yaml
   - MQTT discovery auto-updates entities
   - Restart not required (dynamic entity addition)

3. **Manual Addon Update** (if automatic fails):
   ```bash
   # SSH into Home Assistant
   cd /addons/diematic_solar
   git fetch origin
   git checkout v1.2.0
   docker-compose restart
   ```

### Verification After Update

1. **Check Addon Running**:
   ```bash
   ha logs diematic_solar | tail -20
   ```

2. **Verify MQTT Publish**:
   ```bash
   mosquitto_sub -h localhost -t "diematic/vacation/#"
   # Should see:
   # diematic/vacation/days <value>
   # diematic/vacation/active OFF
   ```

3. **Confirm Home Assistant Entities**:
   - Developer Tools → States
   - Search: `diematic_vacation`
   - Should list 3 entities (sensor, number, switch)

## 📝 Documentation

### Available Docs
- **[VACATION_MODE.md](VACATION_MODE.md)** - Complete vacation mode guide
- **[README.md](README.md)** - General usage
- **[IMPROVEMENTS_v1.2.md](IMPROVEMENTS_v1.2.md)** - Full v1.2 planning document
- **[ERROR_CODES_GUIDE.md](ERROR_CODES_GUIDE.md)** - Error code reference

### Code Comments
- Added vacation-related comments in key sections
- Modbus register references included
- Phase 2/3 TODOs marked for future implementation

## 🔄 Backward Compatibility

✅ **Fully backward compatible**
- No breaking changes to existing MQTT topics
- All existing Zone A/C entities unchanged
- Solar power features (v1.1.0) remain intact
- Addon configuration schema unchanged

## 🐛 Known Limitations

### Phase 1 (Current Release)
- **Read-only**: Cannot write vacation days from Home Assistant yet
- **Static**: vacationMode attribute not yet auto-detected from zone modes
- **Zone Modes**: ANTIGEL must be manually set on boiler or via Zone Mode selector

### Future Work (Phase 2)
- Write support for `vacation/days/set` MQTT topic
- Number entity slider to set 0-99 days
- Validation feedback in Home Assistant UI

### Future Work (Phase 3)
- Automation to set all zone modes to ANTIGEL on switch ON
- Restoration of previous modes on switch OFF
- Persistent storage of vacation schedule

## 📈 Next Steps

**Immediate (Future v1.2.1)**
- Real-world testing of Register 13 reading
- Validation across different boiler firmware versions
- Performance monitoring during polling cycle

**Short Term (Future v1.3)**
- Implement Phase 2: Write support for vacation days
- Add validation UI feedback
- Create vacation day automation templates

**Medium Term (Future v1.4+)**
- Implement Phase 3: Automated zone mode switching
- Calendar integration for vacation scheduling
- Energy savings reporting during vacation

## 🤝 Contributing & Support

### Reporting Issues
GitHub Issues: https://github.com/ploufe/Diematic_solar/issues

### Testing Help Needed
- Boiler models: Diematic 3, Diematic 4, DiematicDelta
- Firmware versions: Pre-2010, 2010-2015, 2015+
- Edge cases: Register 13 at max value (99 days)

### Questions?
- Check [VACATION_MODE.md](VACATION_MODE.md) troubleshooting section
- Review [IMPROVEMENTS_v1.2.md](IMPROVEMENTS_v1.2.md) technical details
- Open GitHub Discussion

## 📄 License

Same as parent repository (Benoit3/Diematic_to_MQTT)

## 🙏 Credits

- **Original**: Benoit3 (Diematic_to_MQTT)
- **Solar Integration & v1.2 Development**: @ploufe

---

**Happy heating! 🔥☀️**
