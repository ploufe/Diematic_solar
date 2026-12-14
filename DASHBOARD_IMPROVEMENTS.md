# Guide d'Amélioration du Dashboard Home Assistant

## 📊 Situation Actuelle

Le dashboard affiche tous les capteurs dans une vue plate, ce qui rend la navigation difficile. Home Assistant dispose de plusieurs mécanismes pour améliorer la présentation :

1. **Groupes** (Groups) - Regrouper les capteurs logiquement
2. **Cartes personnalisées** (Custom Cards) - Affichage avancé
3. **Templating** - Affichage conditionnel
4. **Découverte MQTT** - Chaque capteur déclaré individul­lement

## ✅ Paramètres Actuellement Publiés

### Chaudière & Brûleur (11 capteurs)
- `heater_datetime` - Horloge chaudière
- `type` - Type de régulateur
- `ctrl` - Numéro contrôleur
- `ext_temp` - Température extérieure
- `boiler_temp` - Température chaudière
- `target_temp` - Température cible
- `return_temp` - Température retour
- `water_pressure` - Pression eau
- `power` - Puissance brûleur (%)
- `smoke_temp` - Température fumées
- `ionization_current` - Courant ionisation
- `fan_speed` - Vitesse ventilateur (RPM)
- `burner_status` - État brûleur
- `pump_power` - Puissance pompe
- `alarm` - État alerte/erreur
- `alarm_id` - N° erreur
- `nb_impuls` - Impulsions brûleur
- `fct_brul` - Heures fonctionnement

### Production ECS (3 capteurs)
- `hot_water_pump` - État pompe ECS
- `hot_water_temp` - Température ECS
- `hot_water_mode` - Mode ECS

### Chauffage Solaire (3 capteurs) ☀️
- `solar_temp` - Température capteur solaire
- `solar_boiler_temp` - Température ballon solaire
- `solar_power` - Puissance instantanée

### Zones Chauffage (13 capteurs x 3 zones = 39 capteurs!)
Pour chaque zone (A, B, C):
- `zone_X_temp` - Température zone
- `zone_X_mode` - Mode zone (Jour/Nuit/Antigel)
- `zone_X_pump` - État pompe
- (Zone C uniquement) `zone_C_target_temp` - Température cible calculée
- (Zone C uniquement) `zone_C_departure_temp` - Température départ

## ❓ Paramètres Potentiellement Manquants

D'après le registre Modbus Diematic, les paramètres suivants pourraient être ajoutés:

### Consignes Thermiques (manquantes pour A, B, C)
- `zone_X_day_target` - Consigne jour zone X
- `zone_X_night_target` - Consigne nuit zone X
- `zone_X_antiice_target` - Consigne antigel zone X
- `hot_water_day_target` - Consigne jour ECS
- `hot_water_night_target` - Consigne nuit ECS

### Diagnostic Modbus (très utile)
- `modbus_crc_errors` - Compteur erreurs CRC (nouveau avec rate limiting)
- `modbus_sync_status` - État synchro maître-esclave
- `last_modbus_update` - Timestamp dernier UPDATE réussi

### Consommation Combustible
- `burner_pulsations` - Impulsions jour (registre 251)
- `burner_pulsations_unit` - Impulsions unité
- `fuel_consumption_total` - Consommation cumulée (registres multiples)

---

## 🔧 Implémentation Recommandée

### Étape 1: Ajouter Capteurs Manquants (30 min)
Modifier `src/Diematic32MQTT.py` pour publier les consignes jour/nuit:

```python
# Zone A
buffer.update('zoneA/dayTemp',floatValue(self.zoneADayTargetTemp));
buffer.update('zoneA/nightTemp',floatValue(self.zoneANightTargetTemp));
buffer.update('zoneA/antiiceTemp',floatValue(self.zoneAAntiiceTargetTemp));

# Zone B  
buffer.update('zoneB/dayTemp',floatValue(self.zoneBDayTargetTemp));
buffer.update('zoneB/nightTemp',floatValue(self.zoneBNightTargetTemp));
buffer.update('zoneB/antiiceTemp',floatValue(self.zoneBAntiiceTargetTemp));

# Zone C (déjà implémenté)
# ECS
buffer.update('hotWater/dayTemp', floatValue(...)); # À chercher dans registre
buffer.update('hotWater/nightTemp', floatValue(...));
```

**Registres Modbus à chercher:**
- Zone A: CONS_JOUR_A, CONS_NUIT_A, CONS_ANTIGEL_A
- Zone B: CONS_JOUR_B, CONS_NUIT_B, CONS_ANTIGEL_B  
- Zone C: CONS_JOUR_C, CONS_NUIT_C, CONS_ANTIGEL_C (déjà implémentés)
- ECS: CONS_ECS, CONS_ECS_NUIT

### Étape 2: Créer Groupe dans Home Assistant (15 min)

Ajouter à `configuration.yaml`:

```yaml
homeassistant:
  customize:
    # Chaudière
    sensor.heater_datetime:
      icon: mdi:thermometer
      entity_category: diagnostic
    sensor.boiler_temp:
      friendly_name: "Chaudière - Température actuelle"
      icon: mdi:thermometer
    
    # Zones chauffage
    sensor.zone_a_temp:
      friendly_name: "🏠 Zone A - Température"
      icon: mdi:thermometer
    
    # Solaire
    sensor.solar_temp:
      friendly_name: "☀️ Solaire - Capteur"
      icon: mdi:solar-panel

groups:
  chaudière:
    name: "🔥 Chaudière"
    entities:
      - sensor.heater_datetime
      - sensor.boiler_temp
      - sensor.target_temp
      - binary_sensor.burner_status
      - sensor.power
      
  zones_chauffage:
    name: "🏠 Zones Chauffage"
    icon: mdi:thermometer
    entities:
      - climate.zone_a
      - climate.zone_b
      - climate.zone_c
      
  solaire:
    name: "☀️ Chauffage Solaire"
    icon: mdi:solar-panel
    entities:
      - sensor.solar_temp
      - sensor.solar_boiler_temp
      - sensor.solar_power
      
  diagnostic:
    name: "🔧 Diagnostic"
    icon: mdi:tools
    entities:
      - sensor.modbus_crc_errors
      - binary_sensor.modbus_sync_status
      - sensor.last_modbus_update
```

### Étape 3: Créer Dashboard avec Sections (30 min)

Créer une vue personnalisée avec `panel-glance` ou `custom:button-card`:

```yaml
type: horizontal-stack
cards:
  - type: entities
    title: 🔥 Chaudière
    entities:
      - sensor.boiler_temp
      - sensor.target_temp
      - binary_sensor.burner_status
      - sensor.power
  
  - type: entities  
    title: 🏠 Zone A
    entities:
      - sensor.zone_a_temp
      - sensor.zone_a_mode
      - binary_sensor.zone_a_pump
      - sensor.zone_a_day_target
      - sensor.zone_a_night_target
  
  - type: entities
    title: ☀️ Solaire
    entities:
      - sensor.solar_temp
      - sensor.solar_boiler_temp
      - sensor.solar_power
```

---

## 📋 Registres Modbus à Vérifier

Selon le code Diematic.py, les registres suivants sont définis:

```python
# Zones (Jour/Nuit/Antigel)
CONS_JOUR_A=16; CONS_NUIT_A=17; CONS_ANTIGEL_A=18;
CONS_JOUR_B=23; CONS_NUIT_B=24; CONS_ANTIGEL_B=25;
CONS_JOUR_C=35; CONS_NUIT_C=36; CONS_ANTIGEL_C=37;

# ECS
CONS_ECS=59;
CONS_ECS_NUIT=96;
TEMP_ECS=62;

# Diagnostic
JOUR=108; MOIS=109; ANNEE=110;
NB_IMPULS_DIX=77; NB_IMPULS_UNIT=251;
FCT_BRUL_DIX=78; FCT_BRUL_UNIT=252;

# Solaire (vos registres)
SOLAR_TEMP=467;
SOLAR_BOILER_TEMP=468;
INSTANT_POWER=471;
```

---

## ✨ Résultat Final Esperé

**Avant:** 60+ capteurs en liste plate = **impossible à trouver** ❌

**Après:** Regroupés par section avec descriptions claires = **interface intuitive** ✅

```
🔥 Chaudière
├─ Température: 65.3°C
├─ Cible: 50°C
├─ Brûleur: Marche (23%)
└─ Pression: 1.2 bar

🏠 Zone A           🏠 Zone B           🏠 Zone C
├─ Temp: 19.5°C    ├─ Temp: 20.1°C    ├─ Temp: 21.3°C
├─ Mode: Jour      ├─ Mode: Nuit      ├─ Mode: Jour
├─ Pompe: ON       ├─ Pompe: OFF      ├─ Pompe: ON
├─ Jour: 20°C      ├─ Jour: 18°C      ├─ Jour: 21°C
└─ Nuit: 15°C      └─ Nuit: 15°C      └─ Nuit: 15°C

☀️ Solaire
├─ Capteur: 45.2°C
├─ Ballon: 52.1°C
└─ Puissance: 2.3 kW

🔧 Diagnostic
├─ CRC errors: 487 (last 30s)
├─ Synchro: OK
└─ Last update: 2026-12-14 14:05:23
```

