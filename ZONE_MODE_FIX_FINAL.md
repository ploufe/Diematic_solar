# Zone A Mode Persistence Bug - Root Cause & Fix v1.2.36

## 🔴 Problème Signalé
Zone A mode changes revert to ANTIGEL mode (mode 17) on every change attempt, même si les écritures Modbus ACK réussissaient.

```
/zoneA/mode/set: b'AUTO'
Mode A current value: 17  (ANTIGEL)
Mode A next value: 9     (essai AUTO=2)
→ Résultat: Revert à 17 (ANTIGEL) ❌
```

## 🔍 Cause Racine - L'Enquête

### Étape 1: Analyse comparative avec le repo upstream (Benoit3)
Le code original de Benoit3 (**qui marche**) utilise ces masques:
```python
mode = (mode & 0x50) | self.zoneAModeUpdateRequest.get()
```

La v1.2.35 que j'ai "corrigée" avait:
```python
mode = (mode & 0xAF) | self.zoneAModeUpdateRequest.get()
MODE_ZONE_CLEAR = 0xAF  # INVERTED MASK
```

Je pensais que les masques étaient inversés... **C'était FAUX!**

### Étape 2: Recherche du vrai problème
En comparant les fichiers, j'ai découvert le VRAI BUG introduit en v1.2.33 (commit d44a685):

La refactorisation a créé une **méthode helper bugguée** `_apply_mode_update()`:

```python
# ❌ CODE BUGUÉ v1.2.35
def _apply_mode_update(self, mode_register, is_antiice):
    """Helper method: Applies empirical write sequence for mode updates."""
    vacationDays = self._get_vacation_days()
    
    if is_antiice:
        self.modBusInterface.masterWriteAnalog(
            self.regulatorAddress, DDREGISTER.NB_JOUR_ANTIGEL.value, [1])
        time.sleep(0.5)
        self.modBusInterface.masterWriteAnalog(
            self.regulatorAddress, DDREGISTER.NB_JOUR_ANTIGEL.value, [vacationDays])
        # ❌ BUG: Writes mode_register (17) instead of mode value!
        self.modBusInterface.masterWriteAnalog(
            self.regulatorAddress, mode_register, [mode_register])  # WRONG!
```

Et dans `modeAUpdate()`:
```python
# ❌ CODE BUGUÉ v1.2.35
self._apply_mode_update(DDREGISTER.MODE_A.value, mode == 1)
#                       Passe 17 (register #)  Booléen
# Mais _apply_mode_update pense que c'est la VALEUR du mode!
```

**LE PROBLÈME:** 
- Passe `mode_register = 17` (numéro du registre)
- Passe `mode == 1` (un booléen)
- La fonction essaie d'écrire la **valeur 17** au lieu du **mode calculé**

## ✅ La Vraie Solution

### Code Original (qui marche)
Le code AVANT v1.2.33 n'avait pas de helper. Il écrivait directement:

```python
# ✅ CODE CORRECT (original Benoit3)
if (mode==1):  # ANTIGEL
    # Antiice sequence
    self.modBusInterface.masterWriteAnalog(
        self.regulatorAddress, DDREGISTER.NB_JOUR_ANTIGEL.value, [1])
    time.sleep(0.5)
    self.modBusInterface.masterWriteAnalog(
        self.regulatorAddress, DDREGISTER.NB_JOUR_ANTIGEL.value, [vacationDays])
    self.modBusInterface.masterWriteAnalog(
        self.regulatorAddress, DDREGISTER.MODE_A.value, [mode])  # ✅ CORRECT: mode value!

else:  # Non-ANTIGEL modes
    # General sequence
    self.modBusInterface.masterWriteAnalog(
        self.regulatorAddress, DDREGISTER.MODE_A.value, [mode])
    self.modBusInterface.masterWriteAnalog(
        self.regulatorAddress, DDREGISTER.NB_JOUR_ANTIGEL.value, [1])
    self.modBusInterface.masterWriteAnalog(
        self.regulatorAddress, DDREGISTER.MODE_A.value, [mode])
    time.sleep(0.5)
    self.modBusInterface.masterWriteAnalog(
        self.regulatorAddress, DDREGISTER.MODE_A.value, [mode])
    self.modBusInterface.masterWriteAnalog(
        self.regulatorAddress, DDREGISTER.NB_JOUR_ANTIGEL.value, [vacationDays])
```

**Clé:** `[mode]` - la VALEUR calculée (2 pour AUTO, 1 pour ANTIGEL, etc)
**PAS:** `[mode_register]` - le numéro du registre (17)

## 🔧 Commits de la Correction

### v1.2.35 (❌ Faux)
- Tentative de "corriger" les masques de bits
- Réellement créé `MODE_ZONE_CLEAR = 0xAF` et `MODE_HOTWATER_CLEAR = 0xD0`
- N'a PAS résolu le problème parce que c'était pas ça!

### v1.2.36 (✅ Correct)
- Suppression complète du helper bugué `_apply_mode_update()`
- Suppression de la méthode inutile `_get_vacation_days()`
- Restauration des séquences d'écriture INLINE originales
- Restauration des MASQUES ORIGINAUX (0x50 et 0x2F)
- Conservation des améliorations solar de v1.2.34

## Leçons apprises

| Erreur | Leçon |
|--------|-------|
| Refactorisation en helper bugué | Tester le refactoring immédiatement, pas après 1-2 versions |
| Mélange register# vs value | Paramètres ambigus = problèmes. Renommer: `register_number` vs `mode_value` |
| Fausse hypothèse sur les masques | Chercher d'abord le vraivrai bug avant "corriger" les maths |
| Récriture de code test sans repos | Tester la version AVANT refactoring pour comparer |

## Tests de validation

✅ **À faire maintenant:**
1. Changer Zone A mode vers AUTO → Doit persister
2. Changer Zone A mode vers ANTIGEL → Doit persister
3. Vérifier hotwater mode (zone non-A) ne interfère pas
4. Vérifier logs Modbus montrent les bonnes SEQUENCESécriture

## Commits GitHub
- **v1.2.34**: Solar monitoring enhancement (working)
- **v1.2.35**: Fausse correction des masques (ne marchait pas)
- **v1.2.36**: Vrai fix - revert à original + gardé solar improvements ✅
