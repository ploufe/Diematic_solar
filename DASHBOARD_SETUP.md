# 📊 Configuration Dashboard Home Assistant

## 🎯 Objectif
Transformer une vue plate de 40+ capteurs en **dashboard organisé et lisible** avec groupes logiques.

---

## 🚀 Installation Rapide (5 minutes)

### Option 1: Utiliser Home Assistant UI (Facile ✅)

1. **Ouvrir Home Assistant**
   - Settings → Dashboards → Create Dashboard
   - Nom: "Diematic Solar"

2. **Ajouter les cartes par catégorie**

#### 📊 Chaudière - Général
Créer une **card Entities** avec:
- Horloge Chaudière
- Synchro Horloge (switch)
- Type Régulateur
- N° Erreur
- État Chaudière (Online/Offline)

#### 🌡️ Chaudière - Températures
- Température Chaudière
- Température Cible
- Température Retour
- Température Extérieure
- Pression d'eau

#### 🔥 Brûleur - Contrôle
- État Brûleur (binaire: On/Off)
- Puissance Brûleur (%)
- Puissance Pompe (%)

#### 🔥 Brûleur - Diagnostic
- Température Fumées
- Courant Ionisation
- Vitesse Ventilateur (RPM)
- Heures de Fonctionnement

#### 💧 Eau Chaude Sanitaire
- Pompe ECS (switch)
- Température ECS
- Mode ECS (sélecteur: AUTO/TEMP/PERM)
- Cible ECS Jour (nombre)
- Cible ECS Nuit (nombre)

#### ☀️ Chauffage Solaire
- Température Capteurs
- Température Ballon Solaire
- Puissance Instantanée (W)

#### 🏠 Zone A - Chauffage
- Température Zone A
- Mode (sélecteur: JOUR/NUIT/ANTIGEL)
- Pompe Zone A (switch)
- Cible Jour (nombre)
- Cible Nuit (nombre)
- Cible Antigel (nombre)

#### 🏠 Zone B - Chauffage
Même structure que Zone A

---

### Option 2: Configuration YAML (Plus puissant)

1. **Éditer `configuration.yaml`** dans Home Assistant:
   ```yaml
   # Ajouter au fichier:
   group: !include groups.yaml
   automation: !include automations.yaml
   script: !include scripts.yaml
   ```

2. **Créer le fichier `groups.yaml`**:
   ```bash
   # Dans /config/groups.yaml
   # Copier le contenu de home_assistant_dashboard.yaml
   ```

3. **Redémarrer Home Assistant**

---

## 📋 Checklist Capteurs à Vérifier

### ✅ Actuellement Publiés
- [x] Chaudière: Type, Contrôleur, Températures, Pression
- [x] Brûleur: État, Puissance, Ventilateur, Fumées, Ionisation
- [x] ECS: Pompe, Température, Mode, Cibles J/N
- [x] Solaire: Capteur, Ballon, Puissance
- [x] Zones A/B: Température, Mode, Pompe, Cibles J/N/Antigel

### ⏳ À Vérifier/Ajouter

**Zone B:** Vérifier que tous les capteurs sont publiés
```python
# Dans Diematic32MQTT.py, ligne ~120
buffer.update('zoneB/temp', ...)
buffer.update('zoneB/mode', ...)
buffer.update('zoneB/pump', ...)
buffer.update('zoneB/dayTemp', ...)
buffer.update('zoneB/nightTemp', ...)
buffer.update('zoneB/antiiceTemp', ...)
```

**Zone C (si circuit_c_enabled):** Ajouter les mêmes capteurs
```python
# À implémenter si Zone C existe
buffer.update('zoneC/temp', ...)
buffer.update('zoneC/mode', ...)
# ...
```

**Diagnostic Modbus:**
```python
# À ajouter dans Diematic32MQTT.py
buffer.update('modbus/syncStatus', ...)  # OK / ERROR
buffer.update('modbus/crcErrors', ...)   # Compteur 30s
buffer.update('modbus/lastUpdate', ...)  # Timestamp
```

---

## 🎨 Rendu Visuel

### Avant (Actuellement)
```
📊 Capteurs sans organisation:
├─ Horloge Chaudière
├─ Température Chaudière
├─ Température ECS
├─ Mode Zone A
├─ Puissance Brûleur
├─ Température Capteurs Solaires
├─ Pompe Zone B
├─ ... (20+ autres)
```

### Après (Avec Groupes)
```
🔥 Chaudière - Général
├─ Horloge + Synchro
├─ Type + Erreur
├─ État Online/Offline

🌡️ Chaudière - Températures
├─ Température Chaudière: 20.0°C
├─ Température Cible: 0.0°C
├─ Température Retour: 20.0°C
├─ Température Extérieure: 11.4°C
├─ Pression d'eau: 1.2 bar

🔥 Brûleur - Contrôle
├─ État Brûleur: ❌ OFF
├─ Puissance: 0%
├─ Pompe: 0%

💧 Eau Chaude Sanitaire
├─ Pompe: ✅ ON
├─ Température: 26.7°C
├─ Mode: AUTO
├─ Cible Jour: 50°C
├─ Cible Nuit: 40°C

☀️ Chauffage Solaire
├─ Capteurs: 20.0°C
├─ Ballon: 25.9°C
├─ Puissance: -- W

🏠 Zone A
├─ Température: 17.5°C
├─ Mode: AUTO
├─ Pompe: OFF
├─ Cible Jour: 18.5°C
├─ Cible Nuit: 17.5°C
├─ Antigel: 8.0°C

🏠 Zone B
├─ Vide (non configurée)
```

---

## 🔧 Prochaines Étapes

### Phase 2: Paramètres Manquants
1. **Identifier registres Modbus non publiés** (consulter Excel Diematic)
2. **Ajouter capteurs manquants** dans `Diematic32MQTT.py`
3. **Mettre à jour discovery** dans `Hassio.py`

### Phase 3: Automatisations
1. Alerte si Brûleur défaillant
2. Alerte si Pression basse
3. Historique consommation solaire

---

## 📞 Support

Si les capteurs n'apparaissent pas:
1. Vérifier que l'add-on Diematic a redémarré
2. Vérifier MQTT: Settings → Devices & Services → MQTT
3. Vérifier les topics: `mosquitto_sub -v -t 'home/heater/#'`

