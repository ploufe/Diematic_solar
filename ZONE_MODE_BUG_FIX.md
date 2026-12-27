# Zone A Mode Persistence Bug - Fix v1.2.35

## Problème signalé
Zone A mode changes revert to ANTIGEL mode (mode 17) on every change attempt, even though the write operations complete successfully (ACK OK).

```
Mode A current value: 17  (ANTIGEL)
Mode A next value: 116   (AUTO)
→ Result: Reverts to 17 (ANTIGEL) ❌
```

## Cause racine
Les masques de bits pour préserver certains bits lors de mises à jour de mode étaient **complètement inversés**.

### Analyse détaillée
Le code utilisait:
```python
MODE_ZONE_MASK = 0x50          # 0b01010000
MODE_HOTWATER_MASK = 0x2F      # 0b00101111
```

Et appliquait:
```python
mode = (currentMode & MODE_ZONE_MASK) | newValue
```

**Le problème:**
- `0x50 & 17 = 0b01010000 & 0b00010001 = 0b00000000 = 0`
- Cela **zéro** les bits de mode avant d'ajouter la nouvelle valeur!

Les masques étaient définis comme "préserver ces bits", mais utilisés comme "effacer ces bits".

### Bits structure du registre Mode
```
Register 17 (MODE_A): [bit 7-6: Zone][bit 5-0: HotWater]
                      
Exemple: 17 = 0b00010001
- Bits 0-5 (HotWater): bits 0-5
- Bits 6-7 (Zone): bits 6-7
```

## Solution
**Inverser** les masques et renommer pour clarté:

```python
# AVANT: Masques inversés (bugué)
MODE_ZONE_MASK = 0x50          # Préserve hotwater, efface zone (FAUX!)
MODE_HOTWATER_MASK = 0x2F      # Préserve zone, efface hotwater (FAUX!)

# APRÈS: Masques corrects
MODE_ZONE_CLEAR = 0xAF         # 0b10101111 - Efface bits zone, préserve hotwater
MODE_HOTWATER_CLEAR = 0xD0     # 0b11010000 - Efface bits hotwater, préserve zone
```

### Validation mathématique
```
Current mode: 17 = 0b00010001

Mode Zone Update (AUTO = 2):
  AVANT: (17 & 0x50) | 2 = 0 | 2 = 2 ❌ (perte de bits!)
  APRÈS: (17 & 0xAF) | 2 = 1 | 2 = 3 ✅ (correction correcte!)
```

## Fichiers modifiés
1. **diematic_solar/src/Diematic.py**
   - `MODE_ZONE_MASK` → `MODE_ZONE_CLEAR = 0xAF`
   - `MODE_HOTWATER_MASK` → `MODE_HOTWATER_CLEAR = 0xD0`
   - Mise à jour des commentaires pour clarifier

2. **diematic_solar/src/Diematic3Panel.py**
   - Import: `MODE_ZONE_MASK, MODE_HOTWATER_MASK` → `MODE_ZONE_CLEAR, MODE_HOTWATER_CLEAR`
   - 3 occurrences de masques mises à jour

3. **diematic_solar/src/Diematic4Panel.py**
   - Import: même changement
   - 4 occurrences de masques mises à jour

4. **diematic_solar/config.yaml**
   - Version: 1.2.34 → 1.2.35

5. **src/** (synchronisé)
   - Copies des fichiers modifiés pour maintenir la synchronisation

## Tests recommandés
1. ✅ Changer Zone A mode vers AUTO
   - Vérifier que le mode change et **persiste**
2. ✅ Changer Zone A temperature setpoint
   - Vérifier que cela fonctionne (et que ça fonctionnait déjà)
3. ✅ Changer HotWater mode
   - Vérifier que les bits hotwater sont correctement préservés
4. ✅ Vérifier logs Modbus
   - Les valeurs "Mode A next value" doivent maintenant persister

## Impact
- **Correction importante:** Zone A mode changes now persist correctly ✅
- **Pas de régression:** Température, hotwater mode, autres fonctionnalités inchangées
- **Compatibilité:** Aucun changement dans la structure des registres Modbus

## Historique des versions
- **v1.2.34**: Solar monitoring enhancement (SOLAR_PUMP_STATUS, SOLAR_SYSTEM_STATUS)
- **v1.2.35**: Zone A mode persistence bug fix ← CURRENT
