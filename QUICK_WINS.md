# QUICK WINS - Refactoring Opportunities
## Diematic Solar - Improvements You Can Do Today

---

## Priority 1: ULTRA-QUICK (5-10 minutes each)

### 1. Remove Dead Commented Code (Diematic3Panel.py)

**Files affected:**
- `Diematic3Panel.py` lines 68-85 (40 lines)
- `Diematic4Panel.py` lines 42-60 (40 lines)

**Action:** Delete these commented register read blocks (or add TODO comment if intentional):
```python
# REMOVE THIS:
#update registers 128->191
#reg=self.modBusInterface.masterReadAnalog(self.regulatorAddress,128,64);
#if (reg is not None):
#	self.registers.update(reg);
#else:
#	return(False);
```

**Benefit:** Cleaner code, less confusion  
**Time:** 5 min  
**Risk:** None (already disabled)

---

### 2. Convert RegisterSet to Dataclass (DDModbus.py:50-54)

**Before:**
```python
class RegisterSet:
	address=0;
	data=list();
	
	def __init__(self,address,data):
		self.address=address;
		self.data=data;
```

**After:**
```python
from dataclasses import dataclass
from typing import List

@dataclass
class RegisterSet:
    address: int
    data: List[int]
```

**Benefit:** Modern Python, type hints, automatic __eq__, __repr__  
**Time:** 5 min  
**Risk:** Very Low

---

### 3. Extract Magic Bit Field Numbers (Diematic.py)

**Before:**
```python
self.hotWaterPump=(self.registers[DDREGISTER.BASE_ECS] & 0x20) >>5;
self.burnerStatus=(self.registers[DDREGISTER.BASE_ECS] & 0x08) >>3;
self.zoneAPump=(self.registers[DDREGISTER.BASE_ECS] & 0x10) >>4;
```

**After - Add at top of Diematic.py:**
```python
# Bit field masks and shifts for BASE_ECS register
BURNER_STATUS_MASK = 0x08
BURNER_STATUS_SHIFT = 3
ZONE_A_PUMP_MASK = 0x10
ZONE_A_PUMP_SHIFT = 4
HOTWATER_PUMP_MASK = 0x20
HOTWATER_PUMP_SHIFT = 5

# Then use:
self.hotWaterPump = (self.registers[DDREGISTER.BASE_ECS] & HOTWATER_PUMP_MASK) >> HOTWATER_PUMP_SHIFT
```

**Benefit:** Self-documenting, findable with grep, single point of change  
**Time:** 10 min  
**Risk:** Very Low

---

### 4. Add f-string Formatting (Throughout)

**Before:**
```python
self.logger.debug('Send read request: '+request.hex());
self.logger.warning('Received Frame Length Error: '+ str(len(data)) + 'max is: ' + str(self.FRAME_MAX_LENGTH));
```

**After:**
```python
self.logger.debug(f'Send read request: {request.hex()}')
self.logger.warning(f'Frame Length Error: {len(data)}, max is {self.FRAME_MAX_LENGTH}')
```

**Benefit:** More readable, faster, cleaner  
**Time:** 15 min (search & replace)  
**Risk:** Very Low

---

## Priority 2: QUICK REFACTORS (15-20 minutes each)

### 5. Create Mode Mapping Constants (Diematic.py:19-20)

**Before (scattered throughout):**
```python
# In setters:
if (x=='AUTO'):
    self.zoneAModeUpdateRequest.put(8);
elif (x=='TEMP JOUR'):
    self.zoneAModeUpdateRequest.put(36);

# In refreshAttributes:
if (modeA==8):
    self._zoneAMode='AUTO';
elif (modeA==36):
    self._zoneAMode='TEMP JOUR';
```

**After - Add to Diematic.py top:**
```python
# Mode mappings (string → queue value)
ZONE_MODE_VALUES = {
    'AUTO': 8,
    'TEMP JOUR': 36,
    'TEMP NUIT': 34,
    'PERM JOUR': 4,
    'PERM NUIT': 2,
    'ANTIGEL': 1,
}

# Mode mappings (register code → string)
ZONE_MODE_NAMES = {v: k for k, v in ZONE_MODE_VALUES.items()}

HOTWATER_MODE_VALUES = {
    'AUTO': 0x00,
    'TEMP': 0x50,
    'PERM': 0x10,
}

HOTWATER_MODE_NAMES = {v: k for k, v in HOTWATER_MODE_VALUES.items()}
```

**Then simplify setters:**
```python
@zoneAMode.setter
def zoneAMode(self, x):
    if x in ZONE_MODE_VALUES:
        self.zoneAModeUpdateRequest.put(ZONE_MODE_VALUES[x])
    else:
        self.logger.warning(f'Unknown mode: {x}')
```

**And simplify refreshAttributes:**
```python
mode_code = self.registers[DDREGISTER.MODE_A] & 0x2F
self._zoneAMode = ZONE_MODE_NAMES.get(mode_code)
```

**Benefit:**
- Eliminates 60 lines of repeated if/elif
- Single source of truth
- Easier to test
- Self-documenting

**Time:** 20 min  
**Risk:** Low

---

### 6. Extract Vacation Days Logic (Diematic3Panel.py)

**Before (repeated 3 times):**
```python
# In modeAUpdate, modeBUpdate, modeCUpdate:
timeSinceVacationWrite = time.time() - _lastVacationDaysWriteTime_ref[0]
if (timeSinceVacationWrite < 2.0):
    vacationDays = self.vacationDays if self.vacationDays is not None else 0
    self.logger.debug(f'Using in-memory vacation days during persistence: {vacationDays}');
else:
    currentDays=self.modBusInterface.masterReadAnalog(self.regulatorAddress,DDREGISTER.NB_JOUR_ANTIGEL.value,1);
    vacationDays = currentDays[DDREGISTER.NB_JOUR_ANTIGEL] if (currentDays and DDREGISTER.NB_JOUR_ANTIGEL in currentDays) else 0;
```

**After - Add method to Diematic3Panel:**
```python
def _getVacationDays(self):
    """Get vacation days, respecting persistence window"""
    time_since_write = time.time() - _lastVacationDaysWriteTime_ref[0]
    
    if time_since_write < 2.0:
        # Use cached value during persistence
        result = self.vacationDays if self.vacationDays is not None else 0
        self.logger.debug(f'Using cached vacation days: {result}')
        return result
    
    # Read from device
    current_days = self.modBusInterface.masterReadAnalog(
        self.regulatorAddress,
        DDREGISTER.NB_JOUR_ANTIGEL.value,
        1
    )
    return current_days[DDREGISTER.NB_JOUR_ANTIGEL] if (
        current_days and DDREGISTER.NB_JOUR_ANTIGEL in current_days
    ) else 0

# Then replace 3 blocks with:
vacation_days = self._getVacationDays()
```

**Benefit:**
- Eliminates 50+ duplicate lines
- Centralized persistence logic
- Easier to adjust delay (currently 2.0s)
- Self-documenting intent

**Time:** 15 min  
**Risk:** Very Low

---

### 7. Use List Comprehension (DDModbus.py:140-145, masterReadAnalog)

**Before:**
```python
#return answer as dict
data=dict();
for i in range(0,regNb):
    data[regAddress+i]=0x100*answer[3+2*i]+answer[4+2*i];
return(data);
```

**After:**
```python
# Return answer as dict using comprehension
return {
    regAddress + i: (answer[3 + 2*i] << 8) | answer[4 + 2*i]
    for i in range(regNb)
}
```

**Benefit:** More Pythonic, 2-3x faster, more readable  
**Time:** 10 min  
**Risk:** Very Low

---

### 8. Improve Exception Handling (Diematic32MQTT.py:290+)

**Before:**
```python
def paramSet(client, userdata, message):
    try:
        logger.debug('MQTT msg received :'+message.topic+' '+str(message.payload));
        if message.topic.endswith('Temp/set'):
            tempSet(client, userdata, message);
        elif message.topic.endswith('mode/set'):
            modeSet(client, userdata, message);
        # ... many branches
    except Exception as exc:	
        logger.exception(exc);
```

**After:**
```python
# Define handlers mapping
MQTT_HANDLERS = {
    'Temp/set': tempSet,
    'mode/set': modeSet,
    'date/set': dateSet,
    'days/set': vacationDaysSet,
    'active/set': vacationModeSet,
}

def paramSet(client, userdata, message):
    try:
        logger.debug(f'MQTT msg received: {message.topic} {message.payload}')
        
        # Find handler for this topic
        handler = next(
            (h for suffix, h in MQTT_HANDLERS.items() 
             if message.topic.endswith(suffix)),
            None
        )
        
        if handler:
            handler(client, userdata, message)
        else:
            logger.warning(f'Unknown topic: {message.topic}')
            
    except ValueError as e:
        logger.warning(f'Invalid message value: {e}')
    except Exception as e:
        logger.exception(f'Unexpected error: {e}')
```

**Benefit:**
- Easier to add new handlers
- Specific error handling
- More readable
- Extensible pattern

**Time:** 15 min  
**Risk:** Very Low

---

## Priority 3: ARCHITECTURAL (20-30 minutes)

### 9. Extract Register Read Pattern (Diematic3Panel.py:50-100)

**Before:**
```python
def refreshRegisters(self):
    reg=self.modBusInterface.masterReadAnalog(self.regulatorAddress,1,63);
    if (reg is not None):
        self.registers.update(reg);
    else:
        return(False);
    
    reg=self.modBusInterface.masterReadAnalog(self.regulatorAddress,64,64);
    if (reg is not None):
        self.registers.update(reg);
    else:
        return(False);
    # ... repeats
```

**After - Add to Diematic base class:**
```python
def _readRegisterBlock(self, start_addr, length, fail_on_error=False):
    """Read a block of registers"""
    result = self.modBusInterface.masterReadAnalog(
        self.regulatorAddress, start_addr, length
    )
    if result is not None:
        self.registers.update(result)
        return True
    elif fail_on_error:
        self.logger.error(f'Failed to read registers {start_addr}-{start_addr+length-1}')
        return False
    return False

# Then in Panel classes:
def refreshRegisters(self):
    # Use helper - much cleaner
    blocks = [(1, 63), (64, 64), (384, 64), (448, 24)]
    
    for start, length in blocks:
        if not self._readRegisterBlock(start, length, fail_on_error=True):
            return False
    
    return True
```

**Benefit:**
- Eliminates 40+ lines boilerplate per panel
- DRY principle applied
- Easier to extend
- Centralized error handling

**Time:** 20 min  
**Risk:** Low (backward compatible)

---

### 10. Create Mode Conversion Utility Class

**Before:** Scattered mode conversions throughout

**After - New file `mode_converter.py`:**
```python
class ModeConverter:
    """Centralized mode string ↔ register code conversion"""
    
    ZONE_MODES = {
        'AUTO': (8, 0x08),
        'TEMP JOUR': (36, 0x24),
        'TEMP NUIT': (34, 0x22),
        'PERM JOUR': (4, 0x04),
        'PERM NUIT': (2, 0x02),
        'ANTIGEL': (1, 0x01),
    }
    
    # Reverse mapping for register → string
    _BY_CODE = {code: name for name, (_, code) in ZONE_MODES.items()}
    
    @classmethod
    def stringToValue(cls, mode_str):
        """Convert 'AUTO' → 8 for queue"""
        queue_val, _ = cls.ZONE_MODES.get(mode_str, (None, None))
        if queue_val is None:
            raise ValueError(f'Unknown mode: {mode_str}')
        return queue_val
    
    @classmethod
    def codeToString(cls, register_code):
        """Convert 0x08 → 'AUTO' from register"""
        return cls._BY_CODE.get(register_code)
    
    @classmethod
    def applyModeToRegister(cls, current_reg, new_mode_str, mask=0x2F):
        """Update register with new mode, preserving masked bits"""
        new_val = cls.stringToValue(new_mode_str)
        return (current_reg & ~mask) | (new_val & mask)
```

**Usage:**
```python
# In setter
mode_val = ModeConverter.stringToValue('AUTO')
self.zoneAModeUpdateRequest.put(mode_val)

# In refresh
mode_name = ModeConverter.codeToString(register_value & 0x2F)
self._zoneAMode = mode_name
```

**Benefit:**
- Reusable across all zone types
- Self-documenting
- Easily testable
- Single source of truth

**Time:** 15 min  
**Risk:** Very Low

---

## Implementation Roadmap

### Phase 1 (30 minutes) - Highest impact, lowest risk
1. Remove commented code (5 min)
2. RegisterSet dataclass (5 min)
3. Extract bit field constants (10 min)
4. Add f-string formatting (10 min)

**Result:** Cleaner codebase, 70 LOC removed

### Phase 2 (45 minutes) - Medium complexity
5. Create mode mapping constants (20 min)
6. Extract vacation days logic (15 min)
7. Use list comprehensions (10 min)

**Result:** 110 LOC removed, reduced duplication

### Phase 3 (50 minutes) - Structural improvements
8. Improve exception handling (15 min)
9. Register read pattern helper (20 min)
10. Mode converter utility (15 min)

**Result:** Better architecture, more maintainable

**Total Time:** 2 hours  
**Total LOC Reduction:** ~250 lines  
**Quality Improvement:** Significant

---

## Testing Strategy

After each change:
```bash
# Run existing tests (if any)
python -m pytest

# Manual smoke test
# 1. Can boot application
# 2. Can read registers
# 3. MQTT still publishes
# 4. Mode changes still work
# 5. Logs look normal (no new errors)
```

---

## Files to Modify (in order)

1. `DDModbus.py` - RegisterSet, list comprehensions
2. `Diematic.py` - Constants, mode mappings, bit fields
3. `Diematic3Panel.py` - Vacation days extraction
4. `Diematic4Panel.py` - Vacation days extraction (if present)
5. `Diematic32MQTT.py` - f-strings, exception handling
6. Create `mode_converter.py` - New utility
7. Create `config.py` - Configuration centralization (optional Phase 4)

