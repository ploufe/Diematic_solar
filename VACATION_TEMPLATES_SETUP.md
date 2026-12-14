# 🏖️ VACATION MODE - SETUP GUIDE

## 🎯 Entités Templates pour Vacances

Trois nouvelles entités seront créées pour suivre automatiquement tes vacances:

### 1. **sensor.vacation_return_date** 📅
- **Description**: Date de retour calculée automatiquement
- **Format**: `DD/MM/YYYY`
- **Exemple**: `28/12/2026`
- **Mise à jour**: Automatique quand tu changes le nombre de jours

### 2. **sensor.vacation_status** 🏖️
- **Description**: État lisible du mode vacances
- **Valeurs**: 
  - `Actif - Retour le 28/12`
  - `Inactif`
- **Utile pour**: Affichage sur le dashboard

### 3. **sensor.vacation_countdown_hours** ⏱️
- **Description**: Nombre d'heures restantes
- **Format**: Heures
- **Exemple**: `168` (7 jours)
- **Utile pour**: Automations basées sur le temps

---

## ⚙️ INSTALLATION

### **Option 1: Via configuration.yaml (Recommandé)**

1. Ouvre: **Settings → Developer Tools → YAML**
2. Cherche ou crée la ligne `template:`
3. Remplace par:
```yaml
template: !include template_vacation.yaml
```

4. Place le fichier `template_vacation.yaml` dans `/config/`
5. **Redémarrer Home Assistant** (Settings → System → Restart)

### **Option 2: Configuration YAML Directe**

Ajoute ceci à `configuration.yaml`:

```yaml
template:
  - trigger:
      platform: state
      entity_id:
        - switch.diematic_vacation_mode
        - number.diematic_vacation_days_set
    sensors:
      vacation_return_date:
        unique_id: vacation_return_date
        name: "Date de Retour Vacances"
        icon: mdi:calendar-check
        state: >
          {% if is_state('switch.diematic_vacation_mode', 'on') %}
            {% set days = states('number.diematic_vacation_days_set') | int(0) %}
            {% if days > 0 %}
              {{ (now() + timedelta(days=days)).strftime('%d/%m/%Y') }}
            {% else %}
              Demain (0 jours)
            {% endif %}
          {% else %}
            Non configuré
          {% endif %}
```

Puis redémarrer Home Assistant.

### **Option 3: Avec Home Assistant Companion App**

1. Settings → Automations → Create New Automation
2. Choose "Template" trigger
3. Copier-coller le contenu du fichier

---

## 🎨 AJOUTER AU DASHBOARD

Une fois l'entité créée, ajoute-la au dashboard:

### **Simple Dashboard** (lovelace_simple.yaml)

```yaml
- type: entities
  title: "🏖️ RETOUR DE VACANCES"
  icon: mdi:calendar-clock
  entities:
    - entity: sensor.vacation_status
      name: "État"
    - entity: sensor.vacation_return_date
      name: "Date Retour"
    - entity: sensor.vacation_countdown_hours
      name: "Heures Restantes"
```

### **Mushroom Dashboard** (lovelace_advanced.yaml)

```yaml
- type: custom:mushroom-entity-card
  entity: sensor.vacation_status
  name: "Statut Vacances"
  layout: vertical
  
- type: custom:mushroom-entity-card
  entity: sensor.vacation_return_date
  name: "Date de Retour"
  icon: mdi:calendar-check
  layout: vertical
```

---

## 🔄 AUTOMATES POSSIBLES

Avec ces entités, tu peux créer des automations:

### **Rappel 1 jour avant retour**
```yaml
automation:
  - alias: "Rappel Retour Vacances"
    trigger:
      platform: template
      value_template: "{{ (now() + timedelta(days=1)).strftime('%d/%m/%Y') == states('sensor.vacation_return_date') }}"
    action:
      service: persistent_notification.create
      data:
        title: "🏖️ Retour Demain!"
        message: "Vos vacances se terminent demain"
```

### **Désactiver vacances automatiquement**
```yaml
automation:
  - alias: "Fin Vacances Automatique"
    trigger:
      platform: template
      value_template: "{{ now().strftime('%d/%m/%Y') == states('sensor.vacation_return_date') }}"
    action:
      - service: switch.turn_off
        entity_id: switch.diematic_vacation_mode
      - service: persistent_notification.create
        data:
          title: "✅ Vacances Terminées"
          message: "Mode vacances désactivé automatiquement"
```

---

## 🧪 TEST

Après l'installation:

1. **Settings → Devices & Services → Entities**
2. Cherche: `vacation_return_date`, `vacation_status`, `vacation_countdown_hours`
3. Vérifie l'état
4. Essaye de changer le nombre de jours → l'entité doit se mettre à jour!

---

## 🐛 DÉPANNAGE

### Entités n'apparaissent pas?
- Redémarrer Home Assistant complètement
- Vérifier les logs: Settings → System → Logs
- Vérifier la syntaxe YAML (indentation!)

### Dates incorrectes?
- Vérifier que le timezone de HA est correct
- Settings → System → System Health → Timezone

### Template ne se met pas à jour?
- Vérifier que les entités vacation existent:
  - `switch.diematic_vacation_mode`
  - `number.diematic_vacation_days_set`

---

## 📊 EXEMPLE D'UTILISATION

Scénario: Tu pars en vacances le 15/12 pour 14 jours

1. Ouvrir le dashboard
2. Carte "🏖️ MODE VACANCES"
3. Défini: "14 jours"
4. Active le toggle
5. → Entité affiche: **"Date Retour: 29/12/2026"**
6. → Status affiche: **"Actif - Retour le 29/12"**
7. → Heures affiche: **"336"** (14 × 24)

Le 29/12 → Retour automatique au mode normal ✅

---

**Questions?** Crée une issue sur GitHub ou demande en Automation! 🚀
