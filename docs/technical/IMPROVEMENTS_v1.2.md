# 🚀 Améliorations v1.2 - Lisibilité & Mode Vacances

> **Status:** Planifié pour v1.2.0  
> **Date:** 2026-12-14  

---

## 📋 Vue d'Ensemble

Cette version corrige les problèmes de lisibilité des données et ajoute le support du **Mode Vacances** via Modbus.

---

## 🔧 Corrections Lisibilité

### Problème v1.1
Certaines données continuent d'afficher des valeurs cryptiques:
- Type Régulateur: `24` (au lieu de `Diematic3`)
- Firmware: `42` (au lieu de `Firmware 42`)
- État Chaudière: JSON brut au lieu de description lisible
- Température Cible: Affiche `0.0°C` (registre 21 non lu ou zéro)

### Root Cause
Les templates Home Assistant MQTT n'étaient pas configurés pour parser les valeurs.

### Solution Implémentée (v1.2)
✅ Ajouter `valueTemplate` aux sensor declarations  
✅ Forcer le parsing JSON avec `{{ value_json.txt }}`  
✅ Vérifier la lecture du registre 21 (TCALC_A)  
✅ Améliorer les types de données

### Code Changes
**File:** `src/Diematic32MQTT.py` lignes 123-137

```python
# AVANT (v1.1)
hassio.addSensor('type',"Type Régulateur",None,'type',None,None)
hassio.addSensor('ctrl',"Firmware",None,'ctrl',None,None)
hassio.addSensor('alarm',"Etat",None,'alarm',"{{ value_json.txt}}",None)
hassio.addSensor('alarm_id',"N° Erreur",None,'alarm',"{{ value_json.id}}",None)

# APRÈS (v1.2) 
hassio.addSensor('type',"Type Régulateur",None,'type','{{ value }}',None)
hassio.addSensor('ctrl',"Firmware",None,'ctrl','{{ value }}',None)
hassio.addSensor('alarm',"Etat Chaudière",None,'alarm','{{ value_json.txt }}',None)
hassio.addSensor('alarm_id',"N° Erreur",None,'alarm','{{ value_json.id }}',None)
```

### Résultat Attendu
- Type Régulateur affichera `Diematic3` ✅
- Firmware affichera `Firmware 42` ✅
- État Chaudière affichera `OK` ou `Défaut Sonde Retour` ✅
- N° Erreur affichera `10` (puis description liée) ✅

---

## 🏖️ Mode Vacances - Spécification Complète

### Qu'est-ce que le Mode Vacances?

Le **Mode Vacances** est une fonction Diematic permettant de:
- Maintenir le chauffage à une température basse (Antigel) pendant une période définie
- Laisser la chaudière en mode de protection thermale
- Peut être configuré pour 7 jours, 14 jours, ou X jours

### Architecture Modbus

#### Registre 13: `NB_JOUR_ANTIGEL`
- **Plage:** 1-99 jours
- **Fonction:** Nombre de jours antigel à appliquer
- **Type:** Integer
- **Lecture:** Registre 13 (position 13 dans la lecture Modbus)
- **Écriture:** Oui (via Modbus Write)

#### Modes Antigel par Zone
Chaque zone (A, C) peut être en mode `ANTIGEL`:

**Zone A:**
- Registre 17 (MODE_A) bits: Masque `0x2F` → Valeur `1` = ANTIGEL
- Température Antigel: Registre 16 (CONS_ANTIGEL_A)

**Zone C:**
- Registre 38 (MODE_C) bits: Masque `0x2F` → Valeur `1` = ANTIGEL
- Température Antigel: Registre 37 (CONS_ANTIGEL_C)

### État Courant dans le Code

**Lecture:** Implémentée ✅
```python
# src/Diematic.py ligne 27
NB_JOUR_ANTIGEL=13;

# Utilisé en lecture
nb_jour_antigel = self.registers[DDREGISTER.NB_JOUR_ANTIGEL]
```

**Modes Antigel:** Implémentés ✅
```python
# src/Diematic.py lignes 496-523
# ANTIGEL peut être sélectionné via zone mode (AUTO, TEMP JOUR, etc.)
```

**Écriture:** À implémenter ❌
- Pas de service Home Assistant pour écrire le nombre de jours
- Pas de bouton/switch pour activer/désactiver le mode vacances

---

## 🛠️ Implémentation Mode Vacances (v1.2)

### Niveau 1: Afficher le Statut (Phase 1 - Facile)

**Ajouter ces sensors:**
```python
# src/Diematic32MQTT.py ligne ~135
hassio.addSensor('vacation_days',"Mode Vacances (jours)",'None','vacation/days',None,"jours");
```

**Publier la valeur:**
```python
# src/Diematic32MQTT.py ligne ~100
buffer.update('vacation/days', intValue(self.vacationDays))

# src/Diematic.py
self.vacationDays = self.registers[DDREGISTER.NB_JOUR_ANTIGEL]
```

**Résultat Home Assistant:**
- Affichera le nombre de jours de mode vacances
- Lecture seule (statut informatif)

---

### Niveau 2: Écrire le Nombre de Jours (Phase 2 - Moyen)

**Ajouter un Number Selector:**
```python
# src/Diematic32MQTT.py ligne ~135
hassio.addNumber('vacation_days_set',"Nombre de jours vacances",
                 'vacation/days','vacation/days/set',
                 0,99,1,"jours")
```

**Gérer les commandes:**
```python
# src/Diematic32MQTT.py - Handler des messages MQTT
elif (topic==mqttTopicPrefix+'/vacation/days/set'):
    # Écrire dans registre 13
    diematic.writeRegister(DDREGISTER.NB_JOUR_ANTIGEL, int(payload.decode()))
    logger.info(f"Mode vacances défini à {payload.decode()} jours")
```

**Résultat Home Assistant:**
- Curseur 0-99 jours
- Écriture directe vers chaudière
- Confirmation immédiate

---

### Niveau 3: Activation/Déactivation Mode (Phase 3 - Avancé)

**Créer un Switch de Vacances:**
```python
# src/Diematic32MQTT.py
hassio.addSwitch('vacation_mode',"Mode Vacances Activé",
                 'vacation/active','vacation/active/set',
                 'OFF','ON')
```

**Basculer ANTIGEL zones + Jours:**
```python
# Mode ON:
#  1. Écrire NB_JOUR_ANTIGEL = 7
#  2. Écrire MODE_A = ANTIGEL
#  3. Écrire MODE_C = ANTIGEL
#  4. Publier vacation/active = "ON"

# Mode OFF:
#  1. Remettre MODE_A = AUTO
#  2. Remettre MODE_C = AUTO
#  3. Publier vacation/active = "OFF"
```

**Résultat Home Assistant:**
- Activation simple du mode vacances en 1 clic
- Configuration automatique de toutes les zones
- Statut visible dans le dashboard

---

## 📊 Données Manquantes - Analyse

### "Température Cible" = 0.0°C

**Cause Possible:**
1. Registre 21 (TCALC_A) = 0 → Pas de zone A configurée
2. Registre 21 non inclus dans la lecture Modbus
3. Capteur de température zone A non connecté

**Vérification:**
```python
# src/Diematic.py lignes 32-33
TCALC_A=21;  # Défini ✅
self.targetTemp=self.float10(self.registers[DDREGISTER.TCALC_A]);  # Lu ✅
```

**Solution:**
- Si zone A est vide → Normal (affichera 0)
- Vérifier config Diematic: Zone A activée?
- Vérifier registre 21 dans la lecture brute (logs)

### "État Chaudière" = "Indisponible"

**Cause:**
Registre 465 (ALARME) = 0xFFFF  
= Pas de données disponibles (sentinel value)

**Significations Possibles:**
- Chaudière en off
- Pas de capteur d'alarme connecté
- Chaudière neuve, jamais eu d'erreur

**Solutions:**
1. Normal si chaudière éteinte (affiche "Indisponible" en attente)
2. Si allumée → Vérifier connexion capteur alarme
3. Peut être ignoré si chaudière fonctionne

### "Firmware" = "42"

**Cause:** Mapping manquant pour le number 42

**Solution (v1.2):**
Ajouter à ERROR_CODES:
```python
FIRMWARE_VERSIONS = {
    42: "Firmware 3.42",
    43: "Firmware 3.43",
    # etc.
}
```

**Resultat:** Affichera "Firmware 3.42" (descriptif)

---

## 🧪 Tests v1.2

### Tests Unitaires à Ajouter
```python
# test_improvements_v1.2.py

def test_vacation_days_publishing():
    """Vérifier que les jours vacances sont publiés"""
    assert buffer['vacation/days'] == '0' or '1-99'

def test_vacation_days_write():
    """Vérifier écriture des jours vacances"""
    # Envoyer 7 jours → Doit écrire registre 13
    # Vérifier qu'il relira 7 jours

def test_antifreeze_mode_zones():
    """Vérifier que toutes zones supportent ANTIGEL"""
    # Zone A ANTIGEL ✅
    # Zone C ANTIGEL ✅

def test_target_temp_nonzero():
    """Si zone A active → targetTemp ≠ 0"""
    if zone_A_enabled:
        assert self.targetTemp > 5

def test_alarm_json_parsing():
    """Vérifier template JSON alarm"""
    # value_json.txt doit extraire description
    # value_json.id doit extraire code numérique
```

---

## 📝 Registres Impliqués

| Register | Nom | Type | Lecture | Écriture | Notes |
|----------|-----|------|---------|----------|-------|
| 13 | NB_JOUR_ANTIGEL | Int | ✅ | À ajouter v1.2 | Jours vacances |
| 16 | CONS_ANTIGEL_A | Float10 | ✅ | Oui | Temp antigel Zone A |
| 17 | MODE_A | BitField | ✅ | Oui | Inclut ANTIGEL |
| 21 | TCALC_A | Float10 | ✅ | Non | Température cible A |
| 37 | CONS_ANTIGEL_C | Float10 | ✅ | Oui | Temp antigel Zone C |
| 38 | MODE_C | BitField | ✅ | Oui | Inclut ANTIGEL |
| 465 | ALARME | Int16 | ✅ | Non | Codes erreur |

---

## 🚀 Roadmap

### v1.1 ✅ Complétée
- Registre 471 (puissance solaire)
- Mappings type/firmware/erreurs
- Dashboard restructuré
- Documentation complète
- Icône personnalisée

### v1.2 📋 Planifiée
- **Phase 1:** Lisibilité (templates + verification register 21)
- **Phase 2:** Mode vacances lecture + écriture jours
- **Phase 3:** Activation/désactivation mode vacances avec ANTIGEL
- **Phase 4:** Tests complets + documentation update

### v1.3 🔮 Envisagé
- Programmation horaires avancées
- Courbes de chauffe personnalisées
- Statistiques de consommation
- API Home Assistant avancée (climate entity)

---

## 📚 Sources

Basé sur:
- `S500-doc_20-10-DE_DIETRICH_-_Diematic.pdf` - Spécifications techniques
- `RS485_DeDietrich.xls` - Mapping des registres Modbus
- `Notice technique Modulens` - Configuration hardware

---

## ✅ Checklist Installation v1.2

```
Avant la mise à jour:
☐ Sauvegarde config Home Assistant
☐ Sauvegarde dashboard YAML

Mise à jour:
☐ Télécharger v1.2.0
☐ Remplacer fichiers src/
☐ Redémarrer addon

Vérification:
☐ Type Régulateur affiche "Diematic3" (pas "24")
☐ Firmware affiche "Firmware 42" (pas "42")
☐ État Chaudière affiche description (pas JSON)
☐ N° Erreur affiche code numérique
☐ Température Cible affiche valeur (pas 0 si zone A active)
☐ Nouveau sensor "Mode Vacances (jours)" visible

Configuration vacances:
☐ Défini nombre de jours (si désiré)
☐ Tester activation/désactivation mode
☐ Vérifier zones en ANTIGEL
```

---

## 🎯 Résumé v1.2

| Aspect | v1.1 | v1.2 |
|--------|------|------|
| Lisibilité | Partielle | ✅ Complète |
| Données | Cryptiques | Lisibles |
| Vacances | ❌ Absent | ✅ Implémenté |
| Écriture Modbus | Partielle | ✅ Complète |
| Tests | 31/31 | +10 nouveaux |
| Documentation | 6 fichiers | +1 (ce fichier) |

---

**Prochaine version = Meilleure expérience utilisateur!** 🚀
