# 🎨 Ajouter le Dashboard dans Home Assistant

## ⚡ Méthode la Plus Simple (2 minutes)

### Étape 1: Créer un Dashboard Vide

1. Ouvrir **Home Assistant**
2. Aller à: **Settings → Dashboards → Create Dashboard**
3. Remplir:
   - **Name:** `Diematic Solar`
   - **URL slug:** `diematic-solar`
   - **Icon:** `mdi:solar-panel`
4. Cliquer **Create**

### Étape 2: Importer le Code YAML

1. Cliquer le **📋 menu** (haut-droit du dashboard)
2. Sélectionner **Edit dashboard**
3. Cliquer le **⋮ menu** (haut-droit)
4. Sélectionner **Raw configuration editor**
5. **Supprimer tout le contenu** (Ctrl+A, Delete)
6. **Copier/coller le contenu de `lovelace_diematic.yaml`** (ci-dessous)
7. Cliquer **Save**

---

## 📋 Code à Copier/Coller

Copier **tout le contenu ci-dessous** dans le "Raw configuration editor":

```yaml
type: custom:vertical-layout
layout:
  margin: 10px
  max_cols: 3

cards:
  # ==================== 🔥 CHAUDIÈRE ====================
  
  - type: entities
    title: "🔥 Chaudière - Général"
    icon: mdi:fire-circle
    state_color: false
    entities:
      - entity: sensor.heater_datetime
        name: "Horloge"
      - entity: switch.heater_datetime_set
        name: "Synchro Horloge"
      - entity: sensor.type
        name: "Type Régulateur"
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
        name: "Température Extérieure"
      - entity: sensor.water_pressure
        name: "Pression d'eau"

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
        name: "Puissance Pompe"

  # ==================== 🔧 DIAGNOSTIC ====================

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

  # ==================== 💧 ECS ====================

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

  # ==================== ☀️ SOLAIRE ====================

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

  # ==================== 🏠 ZONES ====================

  - type: entities
    title: "🏠 Zone A - Chauffage"
    icon: mdi:home-thermometer
    state_color: false
    entities:
      - entity: sensor.zone_A_temp
        name: "Température"
      - entity: select.zone_A_mode
        name: "Mode"
      - entity: binary_sensor.zone_A_pump
        name: "Pompe"
      - entity: number.zone_A_temp_day
        name: "Cible Jour"
      - entity: number.zone_A_temp_night
        name: "Cible Nuit"
      - entity: number.zone_A_temp_antiice
        name: "Cible Antigel"

  - type: entities
    title: "🏠 Zone B - Chauffage"
    icon: mdi:home-thermometer
    state_color: false
    entities:
      - entity: sensor.zone_B_temp
        name: "Température"
      - entity: select.zone_B_mode
        name: "Mode"
      - entity: binary_sensor.zone_B_pump
        name: "Pompe"
      - entity: number.zone_B_temp_day
        name: "Cible Jour"
      - entity: number.zone_B_temp_night
        name: "Cible Nuit"
      - entity: number.zone_B_temp_antiice
        name: "Cible Antigel"
```

### Étape 3: Vérifier

1. Après le Save, le dashboard devrait afficher **8 cartes**
2. Si une carte est vide = l'entité n'existe pas encore (c'est normal)
3. Cliquer **X** pour fermer le "Raw configuration editor"

---

## ✅ Si Certaines Entités Manquent

Si vous voyez "Entité non trouvée", c'est normal. Ça signifie:

1. L'add-on Diematic n'a **pas encore redémarré** après la version 1.0.18
2. Ou le capteur **n'est pas configuré** (ex: Zone B désactivée)

**Solution:**
- Settings → Add-ons & Services → Diematic Solar → **Restart**
- Attendre 30 secondes
- Rafraîchir le dashboard (F5)

---

## 🎨 Rendu Final

Vous devriez voir:

```
┌─────────────────────────────────────────────────────────┐
│          🔥 Chaudière - Général                         │
├─────────────────────────────────────────────────────────┤
│ Horloge              │ 14/12/2026 14:30                 │
│ Synchro              │ [NOW]                            │
│ Type Régulateur      │ 24                               │
│ État                 │ Marche                           │
│ N° Erreur            │ null                             │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│          🌡️ Chaudière - Températures                    │
├─────────────────────────────────────────────────────────┤
│ Température Chaudière│ 19.9°C                           │
│ Température Cible    │ 0.0°C                            │
│ Température Retour   │ 20.0°C                           │
│ Température Ext.     │ 11.4°C                           │
│ Pression d'eau       │ 1.2 bar                          │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│          🔥 Brûleur - Contrôle                          │
├─────────────────────────────────────────────────────────┤
│ État Brûleur         │ ❌ OFF                           │
│ Puissance            │ 0%                               │
│ Puissance Pompe      │ 0%                               │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│          💧 Eau Chaude Sanitaire                        │
├─────────────────────────────────────────────────────────┤
│ Pompe ECS            │ ✅ ON                            │
│ Température ECS      │ 26.7°C                           │
│ Mode                 │ AUTO ▼                           │
│ Cible Jour           │ 50°C                             │
│ Cible Nuit           │ 40°C                             │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│          ☀️ Chauffage Solaire                           │
├─────────────────────────────────────────────────────────┤
│ Capteurs             │ 20.0°C                           │
│ Ballon Solaire       │ 25.9°C                           │
│ Puissance            │ -- kW                            │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│          🏠 Zone A - Chauffage                          │
├─────────────────────────────────────────────────────────┤
│ Température          │ 17.5°C                           │
│ Mode                 │ AUTO ▼                           │
│ Pompe                │ ❌ OFF                           │
│ Cible Jour           │ 18.5°C                           │
│ Cible Nuit           │ 17.5°C                           │
│ Cible Antigel        │ 8.0°C                            │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│          🏠 Zone B - Chauffage                          │
├─────────────────────────────────────────────────────────┤
│ (Vide si Zone B désactivée)                             │
└─────────────────────────────────────────────────────────┘
```

---

## 🆘 Troubleshooting

### "Entité non trouvée"
→ L'add-on doit redémarrer après la nouvelle version
→ Restart l'add-on et attendre 60 secondes

### "Le dashboard n'apparaît pas dans le menu"
→ Rafraîchir la page (F5)
→ Ou Settings → Dashboards → vérifier qu'il est listé

### "Les cartes sont désorganisées"
→ Installer le plugin `vertical-layout` si ce n'est pas fait
→ Ou utiliser la version sans `vertical-layout` (voir ci-dessous)

---

## 📌 Version Alternative (Sans Plugin Custom)

Si vous ne pouvez pas installer `vertical-layout`, utilisez cette version standard:

```yaml
views:
  - title: Diematic Solar
    type: masonry
    badges: []
    cards:
      - type: entities
        title: "🔥 Chaudière - Général"
        entities:
          - entity: sensor.heater_datetime
          - entity: switch.heater_datetime_set
          - entity: sensor.type
          - entity: sensor.alarm
          - entity: sensor.alarm_id
      
      # ... (répéter pour les autres cartes)
```

---

## ✅ Prochaines Étapes

Une fois le dashboard en place:

1. **Phase 2:** Ajouter les paramètres manquants
2. **Phase 3:** Implémenter la robustesse Modbus

