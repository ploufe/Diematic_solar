# 🎯 Importer le Dashboard en 30 Secondes

## 📋 À Copier/Coller Directement

Voici le code YAML **adapté à VOS entités réelles**:

```yaml
type: custom:vertical-layout
layout:
  margin: 10px
  max_cols: 3

cards:
  - type: entities
    title: "🔥 Chaudière - Général"
    icon: mdi:fire-circle
    state_color: false
    entities:
      - entity: sensor.heater_datetime
        name: "Horloge"
      - entity: switch.heater_datetime_set
        name: "Synchro"
      - entity: sensor.type
        name: "Type"
      - entity: sensor.alarm
        name: "État"
      - entity: sensor.alarm_id
        name: "N° Erreur"

  - type: entities
    title: "🌡️ Chaudière - Températures"
    icon: mdi:thermometer-lines
    state_color: false
    entities:
      - entity: sensor.boiler_temp
        name: "Température Chaudière"
      - entity: sensor.target_temp
        name: "Température Cible"
      - entity: sensor.return_temp
        name: "Température Retour"
      - entity: sensor.ext_temp
        name: "Température Ext."
      - entity: sensor.water_pressure
        name: "Pression"

  - type: entities
    title: "🔥 Brûleur - Contrôle"
    icon: mdi:flame
    state_color: false
    entities:
      - entity: binary_sensor.burner_status
        name: "État Brûleur"
      - entity: sensor.power
        name: "Puissance"
      - entity: sensor.pump_power
        name: "Pompe Principale"

  - type: entities
    title: "🔧 Brûleur - Diagnostic"
    icon: mdi:chart-line
    state_color: false
    entities:
      - entity: sensor.smoke_temp
        name: "Température Fumées"
      - entity: sensor.ionization_current
        name: "Courant Ionisation"
      - entity: sensor.fan_speed
        name: "Vitesse Ventilateur"
      - entity: sensor.fct_brul
        name: "Heures de Fonctionnement"

  - type: entities
    title: "💧 Eau Chaude Sanitaire"
    icon: mdi:water-heater
    state_color: false
    entities:
      - entity: binary_sensor.hot_water_pump
        name: "Pompe ECS"
      - entity: sensor.hot_water_temp
        name: "Température ECS"
      - entity: select.hot_water_mode
        name: "Mode"
      - entity: number.hot_water_temp_day
        name: "Cible Jour"
      - entity: number.hot_water_temp_night
        name: "Cible Nuit"

  - type: entities
    title: "☀️ Chauffage Solaire"
    icon: mdi:solar-panel
    state_color: false
    entities:
      - entity: sensor.solar_temp
        name: "Capteurs"
      - entity: sensor.solar_boiler_temp
        name: "Ballon Solaire"
      - entity: sensor.solar_power
        name: "Puissance"

  - type: entities
    title: "🏠 Zone A - Chauffage"
    icon: mdi:home-thermometer
    state_color: false
    entities:
      - entity: sensor.zone_a_temp
        name: "Température"
      - entity: select.zone_a_mode
        name: "Mode"
      - entity: binary_sensor.zone_a_pump
        name: "Pompe"
      - entity: number.zone_a_temp_day
        name: "Cible Jour"
      - entity: number.zone_a_temp_night
        name: "Cible Nuit"
      - entity: number.zone_a_temp_antiice
        name: "Cible Antigel"

  - type: entities
    title: "🏠 Zone B - Chauffage"
    icon: mdi:home-thermometer
    state_color: false
    entities:
      - type: custom:text-only-card
        content: "⚠️ Zone B non configurée"
```

## ⚡ Étapes d'Import

1. **Ouvrir Home Assistant**
   - Cliquer le dashboard Diematic Solar (ou en créer un)

2. **Passer en Mode Édition**
   - Cliquer le **crayon** (haut-droit)

3. **Ouvrir l'Éditeur Raw**
   - Menu **⋮** (haut-droit)
   - Sélectionner **Raw configuration editor**

4. **Coller le Code**
   - Sélectionner TOUT (Ctrl+A)
   - Supprimer
   - Coller le YAML ci-dessus

5. **Sauvegarder**
   - Cliquer **Save**
   - Fermer l'éditeur (**X**)

---

## ✅ Vérification

Vous devriez voir:

```
🔥 Chaudière - Général        🌡️ Chaudière - Températures    🔥 Brûleur - Contrôle
   • Horloge                      • Boiler: 19.4°C                • Brûleur: OFF
   • Synchro [NOW]                • Cible: 0.0°C                  • Puissance: 0%
   • Type: 24                     • Retour: 19.4°C                • Pompe: 0%
   • État: Indisponible           • Ext: 11.3°C
   • Erreur: unknown              • Pression: 1.2 bar

🔧 Brûleur - Diagnostic       💧 Eau Chaude Sanitaire         ☀️ Chauffage Solaire
   • Fumées: unknown              • Pompe: OFF                     • Capteurs: 19.5°C
   • Ionisation: 0.0 A            • Température: 26.7°C            • Ballon: 25.9°C
   • Ventilateur: 0 RPM           • Mode: AUTO ▼                   • Puissance: unknown
   • Fonctionnement: unknown      • Jour: 50.0°C
                                  • Nuit: 40.0°C

🏠 Zone A - Chauffage         🏠 Zone B - Chauffage
   • Température: 17.5°C          ⚠️ Zone B non configurée
   • Mode: AUTO ▼
   • Pompe: OFF
   • Jour: 18.5°C
   • Nuit: 17.5°C
   • Antigel: 8.0°C
```

---

## 🎉 C'est Fait!

Le dashboard est maintenant **lisible et organisé**! 

**Prochaines étapes:**
- Phase 2: Ajouter les paramètres manquants
- Phase 3: Robustesse Modbus avancée

