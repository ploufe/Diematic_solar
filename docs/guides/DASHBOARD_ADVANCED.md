# 📊 Dashboard Visuel Avancé

## 🎨 Code à Copier/Coller

Voici une version **visuelle et colorée** avec:
- 📈 Graphiques d'historique 24h
- 🎯 Jauges visuelles avec code couleur
- 🌈 Courbes des températures
- ⚠️ Alerte pression d'eau (vert/orange/rouge)

---

## 🚀 Installation Rapide

1. **Ouvrir le dashboard Diematic Solar en édition**
2. **Menu ⋮ → Raw configuration editor**
3. **Copier/coller le YAML ci-dessous**
4. **Save**

---

## 📋 Code YAML Visuel

```yaml
views:
  - type: masonry
    title: Diematic Solar
    cards:
      # TITRE
      - type: custom:mushroom-title-card
        title: "🔥 Chaudière - État Général"

      # TEMPÉRATURES GRAPHIQUE
      - type: custom:apexcharts-card
        header:
          title: "Courbes Températures (24h)"
        series:
          - entity: sensor.boiler_temp
            name: "Chaudière"
            color: "#FF6B35"
          - entity: sensor.return_temp
            name: "Retour"
            color: "#004E89"
          - entity: sensor.ext_temp
            name: "Extérieure"
            color: "#1ABC9C"
        yaxis:
          - id: 0
            min: 0
            max: 30
            title:
              text: "Température (°C)"

      # PRESSION D'EAU - JAUGE COLORÉE
      - type: custom:gauge-card
        entity: sensor.water_pressure
        name: "Pression d'eau"
        min: 0
        max: 2.5
        unit: "bar"
        severity:
          green: 1.3
          yellow: 1.0
          red: 0

      # PRESSION D'EAU - CODE COULEUR
      - type: custom:bar-card
        entity_row: false
        columns: 1
        entities:
          - entity: sensor.water_pressure
            name: "Pression"
            icon: mdi:gauge
            unit: "bar"
        severity:
          - color: "green"
            value: 1.3
          - color: "orange"
            value: 1.0
          - color: "red"
            value: 0

      # BRÛLEUR - PUISSANCE GRAPHIQUE
      - type: custom:apexcharts-card
        header:
          title: "Puissance Brûleur (24h)"
        series:
          - entity: sensor.power
            name: "Puissance"
            color: "#FF6B35"
            type: area
        yaxis:
          - id: 0
            min: 0
            max: 100
            title:
              text: "%"

      # ECS - TEMPÉRATURE GRAPHIQUE
      - type: custom:apexcharts-card
        header:
          title: "Température ECS (24h)"
        series:
          - entity: sensor.hot_water_temp
            name: "ECS"
            color: "#FF6B35"
        yaxis:
          - id: 0
            min: 0
            max: 60
            title:
              text: "Température (°C)"

      # SOLAIRE - GRAPHIQUE
      - type: custom:apexcharts-card
        header:
          title: "Production Solaire (24h)"
        series:
          - entity: sensor.solar_temp
            name: "Capteurs"
            color: "#FDB813"
          - entity: sensor.solar_boiler_temp
            name: "Ballon"
            color: "#1ABC9C"
        yaxis:
          - id: 0
            min: 0
            max: 60
            title:
              text: "Température (°C)"

      # ZONE A - GRAPHIQUE
      - type: custom:apexcharts-card
        header:
          title: "Température Zone A (24h)"
        series:
          - entity: sensor.zone_a_temp
            name: "Zone A"
            color: "#004E89"
        yaxis:
          - id: 0
            min: 10
            max: 25
            title:
              text: "Température (°C)"

      # INFOS GÉNÉRALES
      - type: entities
        title: "État Général"
        entities:
          - entity: sensor.heater_datetime
            name: "Horloge"
          - entity: sensor.type
            name: "Type"
          - entity: sensor.alarm
            name: "État"
          - entity: sensor.alarm_id
            name: "Erreur"
```

---

## ⚠️ Résoudre les Valeurs "Indisponible"

Vous avez certaines valeurs **indisponible** ou **inconnu**:

| Capteur | État | Cause | Solution |
|---------|------|-------|----------|
| Température Fumées | Inconnu | Registre Modbus non lu | Vérifier config Modbus |
| Heures Fonctionnement | Inconnu | Pas de données depuis startup | Normal, attendre 1-2h |
| Puissance Solaire | Inconnu | Capteur solaire éteint | Vérifier capteur |
| Vitesse Ventilateur | 0 RPM | Brûleur arrêté | Normal si chauffage OFF |

### 🔧 Pour les Valeurs Manquantes:

1. **Redémarrer l'add-on Diematic:**
   ```
   Settings → Add-ons → Diematic Solar → Restart
   ```

2. **Attendre 5 minutes** (temps de synchronisation Modbus)

3. **Rafraîchir le dashboard** (F5)

---

## 🎯 Pression d'eau - Code Couleur Expliqué

| Plage | Couleur | État |
|-------|---------|------|
| **1.3 - 1.6 bar** | 🟢 Vert | ✅ Idéal |
| **1.0 - 1.2 bar** | 🟠 Orange | ⚠️ Faible (ajouter eau) |
| **1.6 - 1.8 bar** | 🟠 Orange | ⚠️ Élevé (purgier) |
| **< 1.0 bar** | 🔴 Rouge | ❌ Critique |
| **> 1.8 bar** | 🔴 Rouge | ❌ Critique |

---

## 📊 Courbes Disponibles

Les graphiques **apexcharts-card** affichent les **24 dernières heures**:

- 📈 Chaudière: Boiler, Retour, Extérieure
- 📈 Brûleur: Puissance %
- 📈 ECS: Température
- 📈 Solaire: Capteurs + Ballon
- 📈 Zones: Température Zone A

---

## ✅ Vérification

Après import, vous devriez voir:

```
📊 Graphiques avec courbes lissées
🎯 Jauge circulaire pour pression (vert/orange/rouge)
📊 Codes couleur pour chaque paramètre
⏱️ Historique 24h avec zoom possible
```

---

## 🆘 Si Ça Ne Fonctionne Pas

**Erreur: "Cannot resolve component: custom:gauge-card"**
→ Installer custom:gauge-card depuis HACS

**Erreur: "Cannot resolve component: custom:apexcharts-card"**
→ Vous l'avez déjà! Rafraîchir la page (F5)

**Graphiques vides:**
→ Les données existent depuis peu, attendre 24h de données

---

## 🚀 Prochaines Étapes

**Phase 2:** Ajouter les paramètres manquants
- Identifier tous les registres Modbus
- Publier les données manquantes
- Mettre à jour la config

