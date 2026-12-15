# ANALYSE SPÉCIFIQUE DES PATTERNS
## Diematic Solar - Modbus, MQTT, Configuration

---

## 1. PATTERN MODBUS - Register Reading

### 1.1 Repetitive Register Read Sequences

**Problème:** Chaque Panel type (`Diematic3Panel`, `Diematic4Panel`) répète le même pattern:

```python
# Diematic3Panel.py refreshRegisters() - ligne 50-66
reg = self.modBusInterface.masterReadAnalog(self.regulatorAddress, 1, 63)
if (reg is not None):
    self.registers.update(reg)
else:
    return(False)

reg = self.modBusInterface.masterReadAnalog(self.regulatorAddress, 64, 64)
if (reg is not None):
    self.registers.update(reg)
else:
    return(False)
```

**Pattern Découvert:** Read → Validate → Update ou Fail

**Code Proposé - Helper Base Class:**
```python
class DieMaticPanelBase(Diematic):
    """Base class with common register reading patterns"""
    
    def _readRegisterBlock(self, start_addr, length):
        """Read a block of registers, return dict or None"""
        result = self.modBusInterface.masterReadAnalog(
            self.regulatorAddress, start_addr, length
        )
        if result is not None:
            self.registers.update(result)
            return result
        return None
    
    def _readRegisterBlockRequired(self, start_addr, length):
        """Read block and fail if it doesn't work"""
        if not self._readRegisterBlock(start_addr, length):
            self.logger.error(f'Failed to read registers {start_addr}-{start_addr+length-1}')
            return False
        return True
    
    def _readRegisterBlocks(self, *blocks):
        """Read multiple blocks, fail if any fails"""
        for start, length in blocks:
            if not self._readRegisterBlockRequired(start, length):
                return False
        return True

# Usage in Diematic3Panel:
def refreshRegisters(self):
    return self._readRegisterBlocks(
        (1, 63),      # Main registers
        (64, 64),     # Extended registers
        (384, 64),    # More data
        (448, 24)     # Solar data
    )
```

**Impact:**
- Élimine 40 lignes de boilerplate
- Centralise logique de validation
- Facilite ajout de blocs
- Plus facile à tester
- Réduit bugs potentiels

**Effort:** 15 min  
**Risque:** Low

---

## 2. PATTERN MQTT - Message Routing & Handling

### 2.1 Topic-to-Handler Routing

**Problème:** Diematic32MQTT.py utilise if/elif chain (lignes 290-305)

```python
def paramSet(client, userdata, message):
    if message.topic.endswith('Temp/set'):
        tempSet(...)
    elif message.topic.endswith('mode/set'):
        modeSet(...)
    elif message.topic.endswith('date/set'):
        dateSet(...)
    # Non-extensible pattern
```

**Pattern Problématique:**
- Hard to add new handlers
- Error handling mixed
- No validation per handler
- Difficult to test individual routes

**Code Proposé - Handler Registry:**
```python
class MQTTHandlerRegistry:
    """Centralized MQTT message routing"""
    
    def __init__(self):
        self.handlers = {}
    
    def register(self, topic_suffix, handler, validators=None):
        """Register a handler for a topic pattern"""
        self.handlers[topic_suffix] = {
            'handler': handler,
            'validators': validators or []
        }
    
    def dispatch(self, topic, message, context):
        """Route message to appropriate handler"""
        for suffix, config in self.handlers.items():
            if topic.endswith(suffix):
                try:
                    # Run validators
                    for validator in config['validators']:
                        validator(message)
                    
                    # Call handler
                    config['handler'](message, context)
                    return True
                except ValueError as e:
                    logger.warning(f'Validation failed for {topic}: {e}')
                    return False
                except Exception as e:
                    logger.exception(f'Error handling {topic}: {e}')
                    return False
        
        logger.warning(f'No handler for {topic}')
        return False

# Setup:
registry = MQTTHandlerRegistry()

# Temperature validators
def validate_temp_range(message):
    value = float(message.payload.decode())
    if not (5 <= value <= 80):
        raise ValueError(f'Temperature {value} out of range [5,80]')

registry.register(
    'Temp/set',
    tempSet,
    validators=[validate_temp_range]
)

registry.register('mode/set', modeSet)
registry.register('date/set', dateSet)

# In callback:
def paramSet(client, userdata, message):
    registry.dispatch(message.topic, message, context={
        'panel': panel,
        'logger': logger
    })
```

**Bénéfices:**
- Extensible sans modifier callback
- Validation centralisée
- Error handling uniform
- Self-documenting

**Effort:** 20 min  
**Risque:** Low (can run in parallel with existing code)

---

### 2.2 Buffer Update Pattern Optimization

**Fichier:** `Diematic32MQTT.py` lignes 115-180 (diematicPublish)  
**Problème:** Nombreux appels à `buffer.update()` avec même pattern

```python
def diematicPublish(self):
    def floatValue(parameter):
        return (f"{parameter:.1f}" if parameter is not None else '');
    
    # 50+ similar calls:
    buffer.update('status', ONLINE if self.availability else OFFLINE)
    buffer.update('date', self.datetime.isoformat() if self.datetime is not None else '')
    buffer.update('type', BOILER_TYPES.get(self.type, f"Inconnu ({self.type})") if self.type is not None else '')
    buffer.update('ext/temp', floatValue(self.extTemp))
    buffer.update('temp', floatValue(self.temp))
    # ... many more
```

**Pattern:** Value extraction + Formatting + Publishing

**Code Proposé - Declarative Mapping:**
```python
class PublishMapping:
    """Declarative MQTT topic to attribute mapping"""
    
    @staticmethod
    def float_formatter(val, decimals=1):
        return f"{val:.{decimals}f}" if val is not None else ''
    
    @staticmethod
    def enum_formatter(val, mapping):
        return mapping.get(val, f"Unknown({val})") if val is not None else ''
    
    @staticmethod
    def bool_formatter(val, on='ON', off='OFF'):
        return on if val else off

# Define mappings declaratively:
BOILER_PUBLISH_MAP = [
    ('status', lambda self: 'Online' if self.availability else 'Offline'),
    ('date', lambda self: self.datetime.isoformat() if self.datetime else ''),
    ('type', lambda self: BOILER_TYPES.get(self.type) if self.type else ''),
    ('ext/temp', lambda self: PublishMapping.float_formatter(self.extTemp)),
    ('temp', lambda self: PublishMapping.float_formatter(self.temp)),
    ('hotWater/pump', lambda self: PublishMapping.bool_formatter(self.hotWaterPump)),
    # ... all 50+ mappings
]

def diematicPublish(self):
    """Publish all defined attributes"""
    for topic, getter in BOILER_PUBLISH_MAP:
        try:
            value = getter(self)
            buffer.update(topic, value)
        except AttributeError as e:
            logger.warning(f'Missing attribute for {topic}: {e}')
        except Exception as e:
            logger.error(f'Error publishing {topic}: {e}')
    
    buffer.send()
```

**Bénéfices:**
- Configuration-driven
- Less code (40+ lines → 10 lines)
- Easy to audit which topics are published
- Consistent error handling
- Can be data-driven from config file

**Effort:** 20 min  
**Risque:** Low

---

## 3. CONFIGURATION PATTERNS

### 3.1 Magic Numbers Everywhere

**Problème:** Constants répartis partout:
- `TEMP_MIN_ECS = 10`, `TEMP_MAX_ECS = 80` (Diematic.py:13-14)
- `0x20`, `0x08`, `0x10` bit masks (dispersed)
- `REFRESH_PERIOD = 60` (line 90)
- `VALIDITY_TIME = 30` (Diematic3Panel.py:290)
- `2.0` (seconds for vacation persistence, 3 places)
- `MASTER_RX_TIMEOUT = 2.5`, `SLAVE_RX_TIMEOUT = 0.5` (DDModbus.py:69-70)

**Pattern:** Configuration spread across code

**Code Proposé - Centralized Config:**
```python
# config.py
from dataclasses import dataclass

@dataclass
class DieMaticConfig:
    """Central configuration for Diematic system"""
    
    # Temperature ranges (°C)
    HOTWATER_MIN_TEMP = 10
    HOTWATER_MAX_TEMP = 80
    HEATING_MIN_TEMP = 5
    HEATING_MAX_TEMP = 30
    
    # Register refresh timing (seconds)
    REGISTER_REFRESH_PERIOD = 60
    VALIDITY_TIMEOUT = 30
    
    # Persistence windows (seconds)
    REGISTER_WRITE_PERSISTENCE = 1.5
    VACATION_DAYS_PERSISTENCE = 2.0
    
    # Modbus timeouts (seconds)
    MODBUS_MASTER_RX_TIMEOUT = 2.5
    MODBUS_SLAVE_RX_TIMEOUT = 0.5
    MODBUS_CLEANING_TIMEOUT = 0.1
    
    # Register read blocks
    REGISTER_BLOCKS = [
        (1, 63),      # Main registers
        (64, 64),     # Extended registers
        (384, 64),    # Boiler data
        (448, 24),    # Solar data
    ]
    
    # Bit field definitions
    class BitFields:
        BASE_ECS_BURNER = (0x08, 3)
        BASE_ECS_ZONE_A_PUMP = (0x10, 4)
        BASE_ECS_HOTWATER_PUMP = (0x20, 5)
        # ... etc

# Usage:
class Diematic:
    def __init__(self, ...):
        self.config = DieMaticConfig()
        self.refreshPeriod = self.config.REGISTER_REFRESH_PERIOD

class DDModbus:
    def __init__(self, ...):
        self.config = DieMaticConfig()
        self.socket.settimeout(self.config.MODBUS_MASTER_RX_TIMEOUT)
```

**Bénéfices:**
- Single source of truth for configs
- Easy to change globally
- Self-documenting
- Can load from YAML/JSON in future
- Type-safe with dataclass

**Effort:** 20 min  
**Risque:** Low

---

## 4. REGISTER MAPPING PATTERNS

### 4.1 Dense Enum -> Declarative Table

**Problème:** DDREGISTER enum (Diematic.py:19-62) immense, peu structuré

```python
class DDREGISTER(IntEnum):
    CTRL=3;
    HEURE=4;
    MINUTE=5;
    # ... 60+ entries
    SOLAR_PUMP_STATUS=469;
    SOLAR_UNKNOWN=470;
    INSTANT_POWER=471
```

**Opportunité:** Structurer par domaine fonctionnel

**Code Proposé:**
```python
from dataclasses import dataclass
from typing import Optional

@dataclass
class RegisterInfo:
    """Metadata about a Diematic register"""
    address: int
    name: str
    unit: Optional[str] = None
    min_val: Optional[float] = None
    max_val: Optional[float] = None
    description: Optional[str] = None
    domain: str = "unknown"

class RegisterMap:
    """Structured register definitions"""
    
    # Boiler core
    CTRL = RegisterInfo(3, "CTRL", description="Firmware version", domain="boiler")
    TEMP_ECS = RegisterInfo(62, "TEMP_ECS", unit="°C×0.1", domain="hotwater")
    TEMP_CHAUD = RegisterInfo(75, "TEMP_CHAUD", unit="°C×0.1", domain="boiler")
    TEMP_EXT = RegisterInfo(7, "TEMP_EXT", unit="°C×0.1", domain="boiler")
    
    # Zone A
    TEMP_AMB_A = RegisterInfo(18, "TEMP_AMB_A", unit="°C×0.1", domain="zone_a")
    MODE_A = RegisterInfo(17, "MODE_A", domain="zone_a")
    
    # Solar
    SOLAR_TEMP = RegisterInfo(467, "SOLAR_TEMP", unit="°C×0.1", domain="solar")
    
    # Build reverse lookup
    _BY_ADDRESS = {}
    _BY_NAME = {}
    
    def __init_subclass__(cls):
        """Auto-build lookup tables"""
        for name, info in vars(cls).items():
            if isinstance(info, RegisterInfo):
                cls._BY_ADDRESS[info.address] = info
                cls._BY_NAME[name] = info
    
    @classmethod
    def getByAddress(cls, addr) -> Optional[RegisterInfo]:
        return cls._BY_ADDRESS.get(addr)
    
    @classmethod
    def getByName(cls, name) -> Optional[RegisterInfo]:
        return cls._BY_NAME.get(name)
    
    @classmethod
    def getSolarRegisters(cls):
        return [info for info in cls._BY_ADDRESS.values() 
                if info.domain == "solar"]

# Usage:
solar_regs = RegisterMap.getSolarRegisters()
info = RegisterMap.getByAddress(467)
print(f"{info.name}: {info.description}")
```

**Bénéfices:**
- Structured, discoverable
- Rich metadata (units, ranges, domains)
- Self-documenting
- Can validate values at read
- Support queries (e.g., "all solar registers")

**Effort:** 25 min  
**Risque:** Low

---

## 5. MODE MAPPING OPTIMIZATION

### 5.1 Mode String ↔ Code Conversion

**Problème:** Mode conversions dispersées et répétées:

```python
# Diematic.py: String → Code (setter)
if (x=='AUTO'):
    self.zoneAModeUpdateRequest.put(8);
elif (x=='TEMP JOUR'):
    self.zoneAModeUpdateRequest.put(36);

# Diematic.py: Code → String (refreshAttributes)
if (modeA==8):
    self._zoneAMode='AUTO';
elif (modeA==36):
    self._zoneAMode='TEMP JOUR';
```

**Pattern:** Bidirectional mapping, repeated 3×

**Code Proposé - ModeConverter Utility:**
```python
class ModeConverter:
    """Convert between mode strings and register values"""
    
    # Unified mappings
    ZONE_MODES = {
        'AUTO': (8, 0x08),
        'TEMP JOUR': (36, 0x24),
        'TEMP NUIT': (34, 0x22),
        'PERM JOUR': (4, 0x04),
        'PERM NUIT': (2, 0x02),
        'ANTIGEL': (1, 0x01),
    }
    
    HOTWATER_MODES = {
        'AUTO': (0, 0x00),
        'TEMP': (0x50, 0x50),
        'PERM': (0x10, 0x10),
    }
    
    @classmethod
    def _build_reverse(cls, mapping):
        """Build register_value → string mapping"""
        return {code: name for name, (_, code) in mapping.items()}
    
    # Pre-built reverse mappings
    _ZONE_MODES_REV = _build_reverse.__func__(None, ZONE_MODES)
    _HOTWATER_MODES_REV = _build_reverse.__func__(None, HOTWATER_MODES)
    
    @classmethod
    def stringToQueueValue(cls, mode_str, is_hotwater=False):
        """String → queue value for mode update request"""
        mapping = cls.HOTWATER_MODES if is_hotwater else cls.ZONE_MODES
        queue_val, _ = mapping.get(mode_str, (None, None))
        if queue_val is None:
            raise ValueError(f'Unknown mode: {mode_str}')
        return queue_val
    
    @classmethod
    def registerToString(cls, register_value, is_hotwater=False):
        """Register code → readable string"""
        mapping = cls._HOTWATER_MODES_REV if is_hotwater else cls._ZONE_MODES_REV
        return mapping.get(register_value & 0x2F)  # Apply mask

# Usage:
# In setter:
queue_val = ModeConverter.stringToQueueValue('AUTO', is_hotwater=False)
self.zoneAModeUpdateRequest.put(queue_val)

# In refreshAttributes:
mode_str = ModeConverter.registerToString(register_value)
self._zoneAMode = mode_str
```

**Bénéfices:**
- Single definition of modes
- Bidirectional conversion in one class
- Less code
- Easier to test
- Mask handling centralized

**Effort:** 15 min  
**Risque:** Low

---

## 6. ERROR HANDLING PATTERNS

### 6.1 Logging - Rate Limited Messages

**Observation:** `RateLimitedLogger` exists in DDModbus.py but not fully utilized

**Code Actuel:**
```python
# DDModbus.py uses it for CRC errors (good)
slaveRequest._logger_wrapper.warning_limited('READ_CRC', 'READ error')

# But regular code doesn't use it:
# Diematic.py:
self.logger.warning('Frame Length Error')  # Could spam!
```

**Code Proposé - Extend RateLimitedLogger Usage:**
```python
# In Diematic.py init:
self._logger_wrapper = RateLimitedLogger(self.logger, interval=60)

# In refreshAttributes:
def _refreshZone(self, ...):
    if zone_temp is None:
        self._logger_wrapper.warning_limited(
            f'zone_{zone}_temp_missing',
            f'Temperature sensor missing for Zone {zone}'
        )

# In loop():
def loop(self):
    # Existing code...
    if not frame:
        # Instead of raw logger.debug
        self._logger_wrapper.debug('No frame received')
```

**Bénéfices:**
- Prevents log spam from repeated errors
- Aggregates errors with counts
- Useful for production stability
- Already partially implemented

**Effort:** 10 min  
**Risque:** Low

---

## PATTERN PRIORITY MATRIX

| Pattern | Location | Type | Reduction | Effort | Risk |
|---------|----------|------|-----------|--------|------|
| Register Read Blocks | Panel files | DRY | -40 LOC | 15min | Low |
| MQTT Handler Registry | MQTT file | Arch | -30 LOC | 20min | Low |
| Buffer Update Mapping | MQTT file | Config | -40 LOC | 20min | Low |
| Centralized Config | Multiple | Config | -20 LOC | 20min | Low |
| Register Map Table | Diematic.py | Struct | +clarity | 25min | Low |
| Mode Converter | Multiple | Util | -50 LOC | 15min | Low |
| Rate Limited Logging | Multiple | Logging | +safety | 10min | Low |

**Total Pattern Improvements:** ~170 LOC reduction + Architecture clarity

