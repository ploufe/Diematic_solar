# ANALYSE DE REFACTORING - Diematic Solar
## Code Base Python Analysis

---

## 1. CODE DUPLIQUÉ - Patterns Répétés (HIGH PRIORITY)

### 1.1 Duplication dans les Mode Updates (Diematic3Panel.py vs Diematic4Panel.py)

**Fichier:** `Diematic3Panel.py` lignes 118-200 & `Diematic4Panel.py` lignes 25-100  
**Problème:** Duplication massive des fonctions `modeAUpdate()`, `modeBUpdate()`, `modeCUpdate()`

**Code Actuel (Diematic3Panel.py, 118-200):**
```python
def modeAUpdate(self):
    if (not(self.zoneAModeUpdateRequest.empty()) or (not(self.hotWaterModeUpdateRequest.empty()) and (self.zoneBMode is None))):
        currentMode=self.modBusInterface.masterReadAnalog(self.regulatorAddress,DDREGISTER.MODE_A.value,1);
        if (currentMode):
            mode=currentMode[DDREGISTER.MODE_A];
            # ... validation logic ...
            if (mode==1):
                self.modBusInterface.masterWriteAnalog(self.regulatorAddress,DDREGISTER.NB_JOUR_ANTIGEL.value,[1]);
                time.sleep(0.5);
                self.modBusInterface.masterWriteAnalog(self.regulatorAddress,DDREGISTER.NB_JOUR_ANTIGEL.value,[vacationDays]);
                self.modBusInterface.masterWriteAnalog(self.regulatorAddress,DDREGISTER.MODE_A.value,[mode]);
            else:
                self.modBusInterface.masterWriteAnalog(self.regulatorAddress,DDREGISTER.MODE_A.value,[mode]);
                # ... repeated writes ...
```

**Code Proposé:**
```python
def _applyModeUpdate(self, mode_register, mode_request_queue, should_read_vacation_days=True):
    """Unified mode update logic for zones A/B/C"""
    if not mode_request_queue.empty():
        currentMode = self.modBusInterface.masterReadAnalog(self.regulatorAddress, mode_register.value, 1)
        if currentMode:
            mode = currentMode[mode_register] & 0x2F
            mode |= mode_request_queue.get()
            self.logger.info(f'Mode {mode_register.name} next value: {mode}')
            
            # Read vacation days once if needed
            vacation_days = self._getVacationDays() if should_read_vacation_days else 0
            
            # Apply empirical write sequence
            self._writeModeSequence(mode_register, mode, vacation_days)
            self.refreshRequest = True

def _writeModeSequence(self, mode_register, mode, vacation_days):
    """Empirical write sequence for mode changes"""
    self.modBusInterface.masterWriteAnalog(self.regulatorAddress, mode_register.value, [mode])
    
    if mode == 1:  # ANTIGEL special case
        self.modBusInterface.masterWriteAnalog(self.regulatorAddress, DDREGISTER.NB_JOUR_ANTIGEL.value, [1])
        time.sleep(0.5)
        self.modBusInterface.masterWriteAnalog(self.regulatorAddress, DDREGISTER.NB_JOUR_ANTIGEL.value, [vacation_days])
    else:
        self.modBusInterface.masterWriteAnalog(self.regulatorAddress, DDREGISTER.NB_JOUR_ANTIGEL.value, [1])
        self.modBusInterface.masterWriteAnalog(self.regulatorAddress, mode_register.value, [mode])
        time.sleep(0.5)
        self.modBusInterface.masterWriteAnalog(self.regulatorAddress, mode_register.value, [mode])
        self.modBusInterface.masterWriteAnalog(self.regulatorAddress, DDREGISTER.NB_JOUR_ANTIGEL.value, [vacation_days])

# Then simplify modeAUpdate/modeBUpdate/modeCUpdate:
def modeAUpdate(self):
    if not self.zoneAModeUpdateRequest.empty() or (not self.hotWaterModeUpdateRequest.empty() and self.zoneBMode is None):
        self._applyModeUpdate(DDREGISTER.MODE_A, self.zoneAModeUpdateRequest)
```

**Bénéfices:**
- Réduit 150+ lignes de code dupliqué
- Maintenance centralisée
- Easier bug fixes (1 place instead of 3)
- Lisibilité améliorée

**Effort:** 30 min  
**Risque:** Medium (empirical write sequences must be preserved exactly)

---

### 1.2 Mode Setter Pattern Duplication (Diematic.py)

**Fichier:** `Diematic.py` lignes 379-443  
**Problème:** 3 mode setters quasi-identiques (`zoneAMode`, `zoneBMode`, `zoneCMode`)

**Code Actuel:**
```python
@zoneAMode.setter
def zoneAMode(self,x):
    self.logger.debug('zone A mode requested:'+str(x));	
    if (x=='AUTO'):
        self.zoneAModeUpdateRequest.put(8);
    elif (x=='TEMP JOUR'):
        self.zoneAModeUpdateRequest.put(36);
    elif (x=='TEMP NUIT'):
        self.zoneAModeUpdateRequest.put(34);
    # ... similar for zoneBMode and zoneCMode

@zoneBMode.setter
def zoneBMode(self,x):
    self.logger.debug('zone B mode requested:'+str(x));	
    if (x=='AUTO'):
        self.zoneBModeUpdateRequest.put(8);
    # ... exact same code
```

**Code Proposé:**
```python
# Create a mapping constant
ZONE_MODE_MAP = {
    'AUTO': 8,
    'TEMP JOUR': 36,
    'TEMP NUIT': 34,
    'PERM JOUR': 4,
    'PERM NUIT': 2,
    'ANTIGEL': 1
}

HOTWATER_MODE_MAP = {
    'AUTO': 0,
    'TEMP': 0x50,
    'PERM': 0x10
}

def _setModeRequest(self, mode_str, queue, mode_map):
    """Generic mode setter"""
    self.logger.debug(f'Mode requested: {mode_str}')
    if mode_str in mode_map:
        queue.put(mode_map[mode_str])
    else:
        self.logger.warning(f'Unknown mode: {mode_str}')

@property
def zoneAMode(self):
    return self._zoneAMode

@zoneAMode.setter
def zoneAMode(self, x):
    self._setModeRequest(x, self.zoneAModeUpdateRequest, self.ZONE_MODE_MAP)
    
# Similar for zoneBMode and zoneCMode
```

**Bénéfices:**
- Élimine 60 lignes dupliquées
- Single source of truth pour les mappings
- Facile à ajouter de nouveaux modes
- Meilleure gestion des erreurs

**Effort:** 15 min  
**Risque:** Low

---

## 2. FONCTIONS COMPLEXES - Simplification

### 2.1 refreshAttributes() - Function Trop Grande (Diematic.py, 500+ lignes totales)

**Fichier:** `Diematic.py` lignes 457-620  
**Problème:** Monolithic function 160+ lignes, nested conditions, repetitive structure

**Code Actuel:**
```python
def refreshAttributes(self, skip_vacation_days_read=False):
    # ... 160+ lignes avec patterns répétés pour A/B/C
    # Zone A logic
    self.zoneATemp=self.float10(self.registers[DDREGISTER.TEMP_AMB_A]);
    if ( (self.zoneATemp is not None ) or self.forceCircuitA):
        modeA=self.registers[DDREGISTER.MODE_A]& 0x2F;
        if (modeA==8):
            self._zoneAMode='AUTO';
        elif (modeA==36):
            # ... 20 lignes pour A
    
    # Zone B logic (identical structure)
    self.zoneBTemp=self.float10(self.registers[DDREGISTER.TEMP_AMB_B]);
    if ( (self.zoneBTemp is not None) or self.forceCircuitB):
        modeB=self.registers[DDREGISTER.MODE_B]& 0x2F;
        # ... exact same 20 lignes
    
    # Zone C logic (identical structure)
    # ... repeat again
```

**Code Proposé:**
```python
def refreshAttributes(self, skip_vacation_days_read=False):
    """Main refresh, delegates to helper methods"""
    self._refreshBoilerAttributes()
    self._refreshHotWaterAttributes()
    self._refreshZoneAttributes(skip_vacation_days_read)
    self._refreshSolarAttributes()
    self.updateCallback()

def _refreshZoneAttributes(self, skip_vacation_days_read=False):
    """Refresh all heating zones"""
    self._refreshZone(
        'A',
        DDREGISTER.TEMP_AMB_A,
        DDREGISTER.MODE_A,
        self.forceCircuitA,
        DDREGISTER.CONS_JOUR_A,
        DDREGISTER.CONS_NUIT_A,
        DDREGISTER.CONS_ANTIGEL_A
    )
    self._refreshZone('B', DDREGISTER.TEMP_AMB_B, ...)
    self._refreshZone('C', DDREGISTER.TEMP_AMB_C, ...)

def _refreshZone(self, zone_name, temp_reg, mode_reg, force_enable, 
                 day_reg, night_reg, antiice_reg):
    """Refresh a single heating zone"""
    zone_temp = self.float10(self.registers[temp_reg])
    if (zone_temp is not None) or force_enable:
        mode_code = self.registers[mode_reg] & 0x2F
        mode_name = self._modeCodeToName(mode_code)
        setattr(self, f'_{zone_name.lower()}Mode', mode_name)
        setattr(self, f'zone{zone_name}Temp', zone_temp)
        # ... other attributes
    else:
        self._clearZoneAttributes(zone_name)

def _modeCodeToName(self, code):
    """Convert mode code to mode name"""
    MODE_MAP = {
        8: 'AUTO', 36: 'TEMP JOUR', 34: 'TEMP NUIT',
        4: 'PERM JOUR', 2: 'PERM NUIT', 1: 'ANTIGEL'
    }
    return MODE_MAP.get(code)
```

**Bénéfices:**
- Réduit 160 → 30 lignes de logique lisible
- Chaque zone traitée uniformément
- Code réutilisable pour delta panel
- Easier testing

**Effort:** 30 min  
**Risque:** Medium (careful with register mappings)

---

## 3. PERFORMANCE ISSUES

### 3.1 Bit Operations Not Extracted (Diematic.py, Diematic3Panel.py)

**Fichier:** `Diematic.py` lignes 530-560, `Diematic3Panel.py` lignes 180+  
**Problème:** Bit operations réutilisées, pas de constantes

**Code Actuel:**
```python
# Multiple occurrences of magic bit values:
self.hotWaterPump=(self.registers[DDREGISTER.BASE_ECS] & 0x20) >>5;
self.burnerStatus=(self.registers[DDREGISTER.BASE_ECS] & 0x08) >>3;
self.zoneAPump=(self.registers[DDREGISTER.BASE_ECS] & 0x10) >>4;
self.zoneBPump=(self.registers[DDREGISTER.OPTIONS_B_C] & 0x10) >>4;
self.zoneCPump=(self.registers[DDREGISTER.OPTIONS_B_C] & 0x20) >>5;

# Mode masking repeated:
mode= (mode & 0x50) | self.zoneAModeUpdateRequest.get();
mode= (mode & 0x2F) | self.hotWaterModeUpdateRequest.get();
```

**Code Proposé:**
```python
# In Diematic.py, create bit mask constants
class BitFields:
    # BASE_ECS register
    BURNER_STATUS_MASK = 0x08
    BURNER_STATUS_SHIFT = 3
    ZONE_A_PUMP_MASK = 0x10
    ZONE_A_PUMP_SHIFT = 4
    HOTWATER_PUMP_MASK = 0x20
    HOTWATER_PUMP_SHIFT = 5
    
    # OPTIONS_B_C register
    ZONE_B_PUMP_MASK = 0x10
    ZONE_B_PUMP_SHIFT = 4
    ZONE_C_PUMP_MASK = 0x20
    ZONE_C_PUMP_SHIFT = 5
    
    # Mode register masks
    ZONE_MODE_MASK = 0x2F
    HOTWATER_MODE_MASK = 0x50
    MODE_ANTIICE = 0x01
    MODE_PERM_NUIT = 0x02
    MODE_PERM_JOUR = 0x04
    MODE_AUTO = 0x08
    MODE_TEMP_NUIT = 0x22
    MODE_TEMP_JOUR = 0x24

def _extractBitField(self, register_val, mask, shift):
    """Extract bit field from register"""
    return (register_val & mask) >> shift

# Usage:
self.hotWaterPump = self._extractBitField(
    self.registers[DDREGISTER.BASE_ECS],
    BitFields.HOTWATER_PUMP_MASK,
    BitFields.HOTWATER_PUMP_SHIFT
)
```

**Bénéfices:**
- Lisibilité améliorée
- Magic numbers éliminés
- Facile à documenter et maintenir
- Réduit erreurs de typage

**Effort:** 15 min  
**Risque:** Low

---

### 3.2 Vacation Days Reading Pattern Repetition (Diematic3Panel.py)

**Fichier:** `Diematic3Panel.py` lignes 140-160, 170-190, 210-230  
**Problème:** Logique vacation days lue 3 fois quasi-identiquement

**Code Actuel:**
```python
# In modeAUpdate()
timeSinceVacationWrite = time.time() - _lastVacationDaysWriteTime_ref[0]
if (timeSinceVacationWrite < 2.0):
    vacationDays = self.vacationDays if self.vacationDays is not None else 0
else:
    currentDays=self.modBusInterface.masterReadAnalog(...);
    vacationDays = currentDays[DDREGISTER.NB_JOUR_ANTIGEL] if (currentDays and DDREGISTER.NB_JOUR_ANTIGEL in currentDays) else 0;

# In modeBUpdate() - identical code

# In modeCUpdate() - identical code
```

**Code Proposé:**
```python
def _getVacationDays(self):
    """Get vacation days from cache or device, respecting persistence window"""
    time_since_write = time.time() - _lastVacationDaysWriteTime_ref[0]
    
    if time_since_write < 2.0:
        # Use cached value during persistence window
        return self.vacationDays if self.vacationDays is not None else 0
    
    # Read from device (safe now)
    current_days = self.modBusInterface.masterReadAnalog(
        self.regulatorAddress,
        DDREGISTER.NB_JOUR_ANTIGEL.value,
        1
    )
    return current_days[DDREGISTER.NB_JOUR_ANTIGEL] if (
        current_days and DDREGISTER.NB_JOUR_ANTIGEL in current_days
    ) else 0

# Then replace 3 blocks with single call:
vacation_days = self._getVacationDays()
```

**Bénéfices:**
- Élimine 60 lignes dupliquées
- Single source for persistence logic
- Easier to change delay (currently 2s)
- More testable

**Effort:** 10 min  
**Risque:** Low

---

## 4. LISIBILITÉ - Amélioration Code Quality

### 4.1 Unused/Commented Code (Diematic3Panel.py, Diematic4Panel.py)

**Fichier:** `Diematic3Panel.py` lignes 68-75, `Diematic4Panel.py` lignes 42-50  
**Problème:** Blocs entiers commentés (register reading ranges)

**Code Actuel:**
```python
#update registers 128->191
#reg=self.modBusInterface.masterReadAnalog(self.regulatorAddress,128,64);
#if (reg is not None):
#	self.registers.update(reg);
#else:
#	return(False);
		
#update registers 191->255
#reg=self.modBusInterface.masterReadAnalog(self.regulatorAddress,192,64);
#if (reg is not None):
#	self.registers.update(reg);
#else:
#	return(False);
```

**Action Proposée:**
- Supprimer les blocs commentés (ou les mettre en TODO avec raison)
- Si intentionnel, ajouter commentaire explicatif:

```python
# NOTE: Registers 128-191 and 192-255 are not supported by Diematic3
# (Diematic4 also doesn't use them). Keep commented for reference.
# TODO: Verify these ranges are truly unsupported across all panel types
```

**Bénéfices:**
- Code plus propre
- Évite confusion des mainteneurs
- Réduit bruit visuel

**Effort:** 5 min  
**Risque:** Low

---

### 4.2 String vs Enum for States

**Fichier:** `Diematic.py` lignes 379-443, `Diematic32MQTT.py` lignes 170-220  
**Problème:** Modes stockés comme strings ('AUTO', 'TEMP JOUR', etc.)

**Code Actuel:**
```python
if ((self.registers[DDREGISTER.MODE_A] & 0x50) ==0):
    self._hotWaterMode='AUTO';
elif ((self.registers[DDREGISTER.MODE_A] & 0x50) ==0x50):
    self._hotWaterMode='TEMP';
elif ((self.registers[DDREGISTER.MODE_A] & 0x50) ==0x10):
    self._hotWaterMode='PERM';
```

**Code Proposé:**
```python
from enum import Enum

class ZoneMode(Enum):
    AUTO = ('AUTO', 8, 0x08)
    TEMP_JOUR = ('TEMP JOUR', 36, 0x24)
    TEMP_NUIT = ('TEMP NUIT', 34, 0x22)
    PERM_JOUR = ('PERM JOUR', 4, 0x04)
    PERM_NUIT = ('PERM NUIT', 2, 0x02)
    ANTIGEL = ('ANTIGEL', 1, 0x01)
    
    def __init__(self, display_name, queue_value, register_code):
        self.display_name = display_name
        self.queue_value = queue_value
        self.register_code = register_code
    
    @classmethod
    def fromRegisterCode(cls, code):
        for mode in cls:
            if mode.register_code == code:
                return mode
        return None

# Usage:
mode = ZoneMode.fromRegisterCode(self.registers[DDREGISTER.MODE_A] & 0x2F)
self._zoneAMode = mode.display_name if mode else None
```

**Bénéfices:**
- Type safety
- Easier refactoring
- Self-documenting code
- IDE autocomplete

**Effort:** 20 min  
**Risque:** Medium (need to update all references)

---

## 5. PYTHON BEST PRACTICES

### 5.1 List/Dict Comprehensions vs Loops

**Fichier:** `Diematic3Panel.py` ligne 73-82 (and similar in display)  
**Problème:** Boucles explicites pour construction dict

**Code Actuel:**
```python
# In slaveRequest.__init__ (DDModbus.py)
for i in range(0,self.regNb):
    self.data[self.regAddress+i]=0x100*data[7+2*i]+data[8+2*i];

# In masterReadAnalog()
data=dict();
for i in range(0,regNb):
    data[regAddress+i]=0x100*answer[3+2*i]+answer[4+2*i];
```

**Code Proposé:**
```python
# In slaveRequest.__init__
self.data = {
    self.regAddress + i: (data[7 + 2*i] << 8) | data[8 + 2*i]
    for i in range(self.regNb)
}

# In masterReadAnalog()
data = {
    regAddress + i: (answer[3 + 2*i] << 8) | answer[4 + 2*i]
    for i in range(regNb)
}
```

**Bénéfices:**
- More Pythonic
- Faster execution
- Concise and clear
- Idiomatic Python

**Effort:** 5 min  
**Risque:** Low

---

### 5.2 Exception Handling Pattern (Diematic32MQTT.py)

**Fichier:** `Diematic32MQTT.py` lignes 310-350  
**Problème:** Bare `except Exception` en plusieurs places

**Code Actuel:**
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

**Code Proposé:**
```python
def paramSet(client, userdata, message):
    """Route MQTT messages to appropriate handlers"""
    handlers = {
        'Temp/set': tempSet,
        'mode/set': modeSet,
        'date/set': dateSet,
        'days/set': vacationDaysSet,
        'active/set': vacationModeSet,
    }
    
    try:
        logger.debug(f'MQTT msg received: {message.topic} {message.payload}')
        
        # Find matching handler
        handler = next(
            (h for suffix, h in handlers.items() if message.topic.endswith(suffix)),
            None
        )
        
        if handler:
            handler(client, userdata, message)
        else:
            logger.warning(f'Unknown topic: {message.topic}')
            
    except ValueError as e:
        logger.warning(f'Invalid message value: {e}')
    except AttributeError as e:
        logger.error(f'Invalid panel state: {e}')
    except Exception as e:
        logger.exception(f'Unexpected error handling {message.topic}: {e}')
```

**Bénéfices:**
- Specific exception handling
- Better error messages
- Dictionary dispatch pattern
- Easier to extend

**Effort:** 10 min  
**Risque:** Low

---

## 6. REGISTER READING - Optimization

### 6.1 RegisterSet Class Minimal Value

**Fichier:** `DDModbus.py` lignes 50-54  
**Problème:** RegisterSet class barely used, could be simplified

**Code Actuel:**
```python
class RegisterSet:
	address=0;
	data=list();
	
	def __init__(self,address,data):
		self.address=address;
		self.data=data;
		
	def __str__(self):
		return('Reg:'+str(self.address)+' data: '+str(self.data));
```

**Code Proposé:**
```python
from dataclasses import dataclass
from typing import List

@dataclass
class RegisterSet:
    """Modbus register write request"""
    address: int
    data: List[int]
    
    def __str__(self):
        return f'Reg:{self.address} data: {self.data}'
```

**Bénéfices:**
- Less boilerplate
- Type hints for IDE
- Better equality/repr automatically
- Modern Python style

**Effort:** 5 min  
**Risque:** Low

---

## 7. MODBUS PROTOCOL - Code Improvements

### 7.1 CRC Calculation Bits Not Optimized

**Fichier:** `DDModbus.py` lignes 41-50  
**Problème:** Bit operations en loop pourraient utiliser table de lookup

**Code Actuel:**
```python
def calc_crc(data):
    crc = 0xFFFF
    for pos in data:
        crc ^= pos 
        for i in range(8):
            if ((crc & 1) != 0):
                crc >>= 1
                crc ^= 0xA001
            else:
                crc >>= 1
    return crc
```

**Code Proposé (Alternative Optimisée):**
```python
# CRC16 lookup table (256 entries, pre-calculated)
_CRC16_TABLE = [
    0x0000, 0xCC01, 0xD801, 0x1400, 0xF001, 0x3C00, 0x2800, 0xE401,
    # ... 248 more entries (can be generated)
]

def calc_crc(data):
    """Calculate CRC16 using lookup table (more efficient)"""
    crc = 0xFFFF
    for byte in data:
        crc = (crc >> 8) ^ _CRC16_TABLE[(crc ^ byte) & 0xFF]
    return crc
```

**Note:** Actual optimization would need full 256-entry table. Current code is correct but inefficient for high-frequency calls.

**Bénéfices:**
- O(n) instead of O(8n) operations
- Useful if profiling shows CRC hotspot
- Pre-calculated tables are standard practice

**Effort:** 15 min (if needed)  
**Risque:** Low (can keep old version as fallback)

---

## SUMMARY TABLE

| Priority | Item | File | Effort | Risk | Impact |
|----------|------|------|--------|------|--------|
| **HIGH** | Mode Updates Duplication | Panel files | 30 min | Medium | -150 LOC |
| **HIGH** | Mode Setter Duplication | Diematic.py | 15 min | Low | -60 LOC |
| **HIGH** | refreshAttributes() Size | Diematic.py | 30 min | Medium | -130 LOC |
| **MEDIUM** | Bit Fields Constants | Diematic.py | 15 min | Low | +Clarity |
| **MEDIUM** | Vacation Days DRY | Diematic3Panel.py | 10 min | Low | -60 LOC |
| **MEDIUM** | Commented Code Cleanup | Panel files | 5 min | Low | -30 LOC |
| **MEDIUM** | String → Enum Modes | Diematic.py | 20 min | Medium | +Type Safety |
| **MEDIUM** | MQTT Handler Dispatch | Diematic32MQTT.py | 10 min | Low | -40 LOC |
| **LOW** | List Comprehensions | Multiple | 5 min | Low | +Pythonic |
| **LOW** | RegisterSet Dataclass | DDModbus.py | 5 min | Low | -8 LOC |
| **LOW** | CRC Table Optimization | DDModbus.py | 15 min | Low | +Performance |

---

## TOTAL IMPACT
- **Lines Eliminated:** 400+ LOC
- **Code Quality:** High
- **Performance Gains:** Moderate (caching, bit operations)
- **Maintenance:** Significantly improved

**Estimated Total Effort:** 180 min (3 hours) for all items  
**Recommended Phase-In:** Start with HIGH priority items (1.5 hours for 250 LOC reduction)

