# 📖 Getting Started - Diematic Solar

Bienvenue dans le repo **Diematic Solar** - Une intégration Home Assistant pour votre chaudière Diematic.

## 🚀 Quick Start

### Pour Installer/Mettre à Jour
```
1. Home Assistant → Settings → Add-ons
2. Chercher "Diematic Solar"
3. Cliquer "Install" ou "Update"
4. Redémarrer l'addon si nécessaire
```

**Détails complets**: [docs/guides/DEPLOYMENT_GUIDE.md](docs/guides/DEPLOYMENT_GUIDE.md)

### Pour Configurer le Dashboard
```
1. Ouvrir Home Assistant → Dashboards
2. Créer un nouveau dashboard
3. Importer depuis: [docs/guides/DASHBOARD_QUICK_IMPORT.md](docs/guides/DASHBOARD_QUICK_IMPORT.md)
```

## 📂 Structure du Repo

```
Diematic_solar/
├── README.md ← Vous êtes ici
├── docs/ ← Toute la documentation
│   ├── technical/ ← Spécifications techniques
│   ├── guides/ ← Guides d'utilisation
│   └── resources/ ← PDFs, XLS, etc.
├── src/ ← Code source Python
├── tests/ ← Tests unitaires
├── diematic_solar/ ← Addon Home Assistant
└── lovelace_diematic_final.yaml ← Dashboard YAML
```

## 🎯 Naviguer par Sujet

### 🔥 C'est Ma Première Fois
1. Lire: [README.md original](README.md) (documentation constructeur)
2. Installer: [docs/guides/DEPLOYMENT_GUIDE.md](docs/guides/DEPLOYMENT_GUIDE.md)
3. Configurer: [docs/guides/DASHBOARD_QUICK_IMPORT.md](docs/guides/DASHBOARD_QUICK_IMPORT.md)

### 🏖️ Mode Vacances (v1.2.0)
1. Vue d'ensemble: [docs/technical/VACATION_MODE.md](docs/technical/VACATION_MODE.md)
2. Spécifications: [docs/technical/IMPROVEMENTS_v1.2.md](docs/technical/IMPROVEMENTS_v1.2.md)
3. Status: [docs/V1.2.0_IMPLEMENTATION_SUMMARY.md](docs/V1.2.0_IMPLEMENTATION_SUMMARY.md)

### ❌ Code d'Erreur?
→ [docs/technical/ERROR_CODES_GUIDE.md](docs/technical/ERROR_CODES_GUIDE.md)

### 📊 Améliorer le Dashboard
1. Rapide: [docs/guides/DASHBOARD_QUICK_IMPORT.md](docs/guides/DASHBOARD_QUICK_IMPORT.md)
2. Complet: [docs/guides/DASHBOARD_SETUP.md](docs/guides/DASHBOARD_SETUP.md)
3. Avancé: [docs/guides/DASHBOARD_ADVANCED.md](docs/guides/DASHBOARD_ADVANCED.md)

### 👨‍💻 Développer/Contribuer
1. Architecture: [docs/V1.2.0_IMPLEMENTATION_SUMMARY.md](docs/V1.2.0_IMPLEMENTATION_SUMMARY.md)
2. Spécifications: [docs/technical/IMPROVEMENTS_v1.2.md](docs/technical/IMPROVEMENTS_v1.2.md)
3. Ressources: [docs/resources/](docs/resources/)

## 📚 Documentation Complète

**Accès Direct par Type:**

### Technical Specifications
- [VACATION_MODE.md](docs/technical/VACATION_MODE.md) - Mode Vacances complet
- [ERROR_CODES_GUIDE.md](docs/technical/ERROR_CODES_GUIDE.md) - Tous les codes d'erreur
- [IMPROVEMENTS_v1.2.md](docs/technical/IMPROVEMENTS_v1.2.md) - v1.2 spécifications

### Installation & Deployment
- [DEPLOYMENT_GUIDE.md](docs/guides/DEPLOYMENT_GUIDE.md) - Instructions complètes
- [README_CHANGES.md](docs/guides/README_CHANGES.md) - Changements rapides

### Dashboard Configuration
- [DASHBOARD_QUICK_IMPORT.md](docs/guides/DASHBOARD_QUICK_IMPORT.md) - Import en 2 min
- [DASHBOARD_SETUP.md](docs/guides/DASHBOARD_SETUP.md) - Setup complet
- [VISUAL_IMPROVEMENTS.md](docs/guides/VISUAL_IMPROVEMENTS.md) - Avant/Après

### Version Info
- [CHANGELOG_v1.2.0.md](docs/CHANGELOG_v1.2.0.md) - Notes de version
- [V1.2.0_IMPLEMENTATION_SUMMARY.md](docs/V1.2.0_IMPLEMENTATION_SUMMARY.md) - Résumé implémentation

**[➡️ Accès à toute la doc](docs/README.md)**

## 🔑 Concepts Clés

### Mode Vacances (v1.2.0)
Monitorez et contrôlez la protection antigel de votre chaudière:
- **Phase 1 (v1.2.0)**: Affichage lecture seule ✅
- **Phase 2 (Futur)**: Écrire le nombre de jours
- **Phase 3 (Futur)**: Automatisation complète

### MQTT Topics
```
diematic/
├── status → EN_LIGNE / HORS_LIGNE
├── temp → Température chaudière
├── solar/ → Données solaires
├── zoneA/ → Zone chauffage A
├── zoneC/ → Zone chauffage C
└── vacation/ → Mode vacances (NEW v1.2.0)
```

### Registres Modbus Clés
| Register | Nom | Description |
|----------|-----|-------------|
| 13 | NB_JOUR_ANTIGEL | Jours protection antigel (Mode Vacances) |
| 471 | INSTANT_POWER | Puissance solaire instantanée |
| 465 | ALARME | Code d'erreur |
| 21 | TCALC_A | Température cible Zone A |

## 🛠️ Configuration

### Configuration minimale
```yaml
# conf/Diematic32MQTT.conf
[Modbus]
ip = 192.168.1.X
port = 502
regulatorAddress = 1

[MQTT]
server = 192.168.1.X
port = 1883
username = mqtt_user
password = mqtt_pass
```

**Détails complets**: [docs/guides/DEPLOYMENT_GUIDE.md](docs/guides/DEPLOYMENT_GUIDE.md)

## 📦 Versions

| Version | Date | Features |
|---------|------|----------|
| **1.2.0** | Dec 2024 | Mode Vacances Phase 1, Lecture register 13 ✅ |
| 1.1.0 | Dec 2024 | Puissance solaire, Clarté données |
| 1.0.18 | — | Base Benoit3/Diematic_to_MQTT |

**Changelog complet**: [docs/CHANGELOG_v1.2.0.md](docs/CHANGELOG_v1.2.0.md)

## 🐛 Problèmes?

### Les données ne s'affichent pas
→ Voir [docs/guides/DEPLOYMENT_GUIDE.md#Troubleshooting](docs/guides/DEPLOYMENT_GUIDE.md)

### Code d'erreur incompréhensible?
→ Consulter [docs/technical/ERROR_CODES_GUIDE.md](docs/technical/ERROR_CODES_GUIDE.md)

### Dashboard ne s'importe pas?
→ Lire [docs/guides/DASHBOARD_SETUP.md](docs/guides/DASHBOARD_SETUP.md)

### Besoin d'aide?
1. Vérifier la documentation pertinente
2. Ouvrir une issue: https://github.com/ploufe/Diematic_solar/issues

## 📞 Support & Ressources

| Ressource | Lien |
|-----------|------|
| **GitHub** | https://github.com/ploufe/Diematic_solar |
| **Home Assistant** | https://www.home-assistant.io/ |
| **MQTT** | https://mqtt.org/ |
| **Modbus** | docs/resources/ |

## 📝 Licence

Same as parent repository (Benoit3/Diematic_to_MQTT)

## 🙏 Crédits

- **Original**: Benoit3 (Diematic_to_MQTT)
- **Solar Integration & v1.2 Development**: @ploufe

---

**Prêt à commencer?** → [docs/guides/DEPLOYMENT_GUIDE.md](docs/guides/DEPLOYMENT_GUIDE.md) ⭐

**Documentation complète:** → [docs/README.md](docs/README.md)
