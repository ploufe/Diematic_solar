# 🌞 Amélioration du Suivi Solaire v1.2.34

## 🎯 Objectif

Améliorer le monitoring du système solaire avec:
- État détaillé de la pompe solaire (lisible)
- État du système solaire (détection panne)
- Codes d'erreur en français pour humains

## 📊 Nouveaux Capteurs MQTT

### 1. **État Pompe Solaire** 🔄
**Topic:** `home/heater/boiler/solar/pumpStatus`

**Valeurs possibles:**
```
"Arrêt normal"           → Pompe éteinte (tout va bien)
"Pompe en marche"        → Fonctionnement normal
"Pompe active"           → Pompe active (alimentation OK)
"Arrêt système"          → Arrêt du système solaire
"Erreur/Indisponible"    → Défaut détecté
"Code inconnu (0xXXXX)"  → Code non reconnu (à rapporter!)
```

**Exemple de log:**
```
2026-12-15 09:56:18 - Diematic - INFO - Solar status: Pump=[Pompe active] System=[Actif]
Publish :home/heater/boiler/solar/pumpStatus "Pompe active"
```

---

### 2. **État Système Solaire** 🌡️
**Topic:** `home/heater/boiler/solar/systemStatus`

**Valeurs possibles:**
```
"Arrêt"                  → Système arrêté
"Actif"                  → Système fonctionnant normalement
"Panne détectée"         → ⚠️ ALERTE: Perte pression/Défaut
"Indisponible"           → Capteur/Registre non disponible
"Code inconnu (0xXXXX)"  → Code à investiguer
```

**Exemple de log:**
```
2026-12-15 09:56:18 - Diematic - INFO - Solar status: Pump=[Pompe active] System=[Actif]
Publish :home/heater/boiler/solar/systemStatus "Actif"
```

---

## 📈 Registres Modbus Utilisés

| Registre | Hex | Valeur | Signification |
|----------|-----|--------|---------------|
| 467 | 0x1D3 | 383 | Température capteur (38.3°C) |
| 468 | 0x1D4 | 419 | Température ballon (41.9°C) |
| 469 | 0x1D5 | 32769 | **État pompe** (0x8001 = Actif) |
| 470 | 0x1D6 | 32769 | **État système** (0x8001 = Actif) |
| 471 | 0x1D7 | 0 | Puissance instantanée (kW) |

---

## 🔧 Codes Détection de Panne

### Perte de Pression Circuit Solaire
```
Registre 470 = 0x8000 → "Panne détectée"
⬇️
Action: Vérifier pression circuit solaire
```

**À surveiller dans les logs:**
```
Publish :home/heater/boiler/solar/systemStatus "Panne détectée"
```

---

### Arrêt Pompe Anormal
```
Registre 469 = 0x0000 → "Arrêt normal" (OK)
Registre 469 = 0xFFFF → "Erreur/Indisponible" (⚠️)
```

**À surveiller dans les logs:**
```
Publish :home/heater/boiler/solar/pumpStatus "Erreur/Indisponible"
```

---

## 🏠 Intégration Home Assistant

### Nouveaux Capteurs Disponibles

```yaml
# Automation: Alerte perte pression
automation:
  - alias: "Alerte Perte Pression Solaire"
    trigger:
      platform: state
      entity_id: sensor.etat_systeme_solaire
      to: "Panne détectée"
    action:
      service: persistent_notification.create
      data:
        title: "⚠️ Système Solaire"
        message: "Perte de pression circuit solaire détectée!"
        
# Automation: Alerte Pompe Défaillante
  - alias: "Alerte Pompe Solaire"
    trigger:
      platform: state
      entity_id: sensor.etat_pompe_solaire
      to: "Erreur/Indisponible"
    action:
      service: persistent_notification.create
      data:
        title: "⚠️ Pompe Solaire"
        message: "Défaut pompe solaire - Vérifier alimentation électrique"
```

---

## 📊 Dashboard Recommended

```
┌─────────────────────────────────────┐
│   MONITORING SYSTÈME SOLAIRE v1.2.34 │
├─────────────────────────────────────┤
│                                     │
│  Capteur:        38.3°C             │
│  Ballon:         41.9°C             │
│  Puissance:      0.0 kW             │
│                                     │
│  Pompe:    🟢 Pompe active          │
│  Système:  🟢 Actif                 │
│                                     │
└─────────────────────────────────────┘
```

---

## 🔍 Troubleshooting

### Pompe = "Arrêt normal" et Système = "Arrêt"
✅ **Normal** → Nuit/Nuages/Consigne atteinte

### Pompe = "Pompe active" et Système = "Actif"
✅ **Normal** → Captage solaire en cours

### Pompe = "Pompe active" mais Système = "Panne détectée"
⚠️ **ALERTE** → Perte pression → Vérifier:
- Pression circuit (manomètre)
- Fuite circuit solaire
- Clapet antiretour

### Pompe = "Erreur/Indisponible"
⚠️ **ALERTE** → Défaut pompe/électrique → Vérifier:
- Alimentation électrique pompe
- Contacteur solaire
- Carte de commande

---

## 📋 Code Implémentation

### DDREGISTER
```python
class DDREGISTER(IntEnum):
    SOLAR_PUMP_STATUS = 469
    SOLAR_UNKNOWN = 470
```

### Décodage
```python
SOLAR_PUMP_CODES = {
    0x0000: "Arrêt normal",
    0x0001: "Pompe en marche",
    0x8001: "Pompe active",
    0x8000: "Arrêt système",
    0xFFFF: "Erreur/Indisponible"
}

SOLAR_SYSTEM_CODES = {
    0x0000: "Arrêt",
    0x8001: "Actif",
    0x8000: "Panne détectée",
    0xFFFF: "Indisponible"
}
```

### Publication MQTT
```python
buffer.update('solar/pumpStatus', self.solarPumpStatusText)
buffer.update('solar/systemStatus', self.solarSystemStatusText)
```

### Home Assistant Discovery
```python
hassio.addSensor('solar_pump_status', "État Pompe Solaire", None, 'solar/pumpStatus', None, None)
hassio.addSensor('solar_system_status', "État Système Solaire", None, 'solar/systemStatus', None, None)
```

---

## 📌 Notes

- Les codes `0x8001` = Bit 15 activé (bit de statut) + données
- Les codes sont en français pour clarté utilisateur
- Codes inconnus affichent leur valeur hex: "Code inconnu (0xXXXX)"
- À investiguer: Le registre 470 pourrait aussi être débit, pression, ou valve
- Envoyer les codes nouveaux trouvés pour améliorer la documentation

---

## ✅ Version

- **v1.2.34** - Suivi solaire amélioré avec codes lisibles
- Registres: 467, 468, 469, 470, 471
- Nouveaux: Pump Status, System Status
- Détection panne: Oui ✅

