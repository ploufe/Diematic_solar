# Documentation - Diematic Solar Addon

Organisation de la documentation pour l'addon Home Assistant Diematic Solar.

## 📂 Structure

### `/docs` - Racine Documentation

**Fichiers principaux:**
- **CHANGELOG_v1.2.0.md** - Notes de version complètes de v1.2.0
- **V1.2.0_IMPLEMENTATION_SUMMARY.md** - Résumé implémentation et statut

### `/docs/technical` - Documentation Technique

Spécifications techniques, références de codes, et détails d'implémentation.

| Fichier | Description |
|---------|------------|
| VACATION_MODE.md | Guide complet du Mode Vacances (Phase 1/2/3) |
| ERROR_CODES_GUIDE.md | Référence de tous les codes d'erreur Diematic |
| IMPROVEMENTS_v1.2.md | Spécification détaillée des améliorations v1.2 |
| IMPROVEMENTS.md | Améliorations v1.1 et anciennes versions |
| CHANGES_SUMMARY.md | Résumé des changements techniques |

### `/docs/guides` - Guides Utilisateur

Guides pratiques pour installation, déploiement, et utilisation.

| Fichier | Description |
|---------|------------|
| DEPLOYMENT_GUIDE.md | Instructions de déploiement dans Home Assistant |
| DOCUMENTATION_INDEX.md | Index complet de la documentation |
| README_CHANGES.md | Guide rapide des changements |
| DASHBOARD_SETUP.md | Configuration du dashboard initial |
| DASHBOARD_QUICK_IMPORT.md | Import rapide du dashboard |
| DASHBOARD_IMPORT.md | Instructions détaillées d'import |
| DASHBOARD_ADVANCED.md | Configuration avancée du dashboard |
| DASHBOARD_IMPROVEMENTS.md | Améliorations du dashboard v1.1 |
| VISUAL_IMPROVEMENTS.md | Guide avant/après des améliorations visuelles |

### `/docs/resources` - Ressources Techniques

Spécifications constructeur et documents techniques de référence.

| Ressource | Type | Description |
|-----------|------|-------------|
| S500-doc_20-10-DE_DIETRICH_-_Diematic.pdf | PDF | Manuel technique Diematic S500 |
| ModBus_Parameter_Addresses_v0.2_IsystemModifWITLakanal.ods | ODS | Adresses des paramètres Modbus |
| RS485_DeDietrich.xls | XLS | Référence RS485 De Dietrich |
| Notice technique et d'installation Modulens AGC15 AGC25 et AGC35.pdf | PDF | Guide technique Modulens |

## 🔍 Accès Rapide par Sujet

### Pour Installer/Mettre à Jour
1. Lire: **docs/guides/DEPLOYMENT_GUIDE.md**
2. Consulter: **docs/CHANGELOG_v1.2.0.md** (si mise à jour)

### Pour Comprendre le Mode Vacances
1. Lire: **docs/technical/VACATION_MODE.md** (guide complet)
2. Référence: **docs/technical/IMPROVEMENTS_v1.2.md** (Phase 1/2/3)

### Pour Configurer le Dashboard
1. Rapide: **docs/guides/DASHBOARD_QUICK_IMPORT.md**
2. Détaillé: **docs/guides/DASHBOARD_SETUP.md**
3. Avancé: **docs/guides/DASHBOARD_ADVANCED.md**

### Pour Comprendre les Codes d'Erreur
1. Consulter: **docs/technical/ERROR_CODES_GUIDE.md**
2. Référence technique: **docs/resources/** (PDF manuels)

### Pour Développer/Contribuer
1. Lire: **docs/V1.2.0_IMPLEMENTATION_SUMMARY.md** (architecture)
2. Consulter: **docs/technical/IMPROVEMENTS_v1.2.md** (spécifications)
3. Référence: **docs/resources/** (Modbus, RS485)

## 📚 Navigation Principale

```
Diematic_solar/
├── README.md ← Point d'entrée principal
├── docs/ ← Vous êtes ici
│   ├── CHANGELOG_v1.2.0.md
│   ├── V1.2.0_IMPLEMENTATION_SUMMARY.md
│   ├── technical/
│   ├── guides/
│   └── resources/
├── src/ ← Code source Python
├── tests/ ← Tests unitaires
└── diematic_solar/ ← Addon Home Assistant
```

## 📌 Versions et Mises à Jour

| Version | Date | Statut | Changelog |
|---------|------|--------|-----------|
| 1.2.0 | Dec 2024 | ✅ Production | docs/CHANGELOG_v1.2.0.md |
| 1.1.0 | Dec 2024 | ✅ Release | Inclus dans 1.2.0 |
| 1.0.18 | — | 📦 Basée sur | Benoit3/Diematic_to_MQTT |

## 🔗 Ressources Externes

- **GitHub Repository**: https://github.com/ploufe/Diematic_solar
- **Home Assistant Addon Store**: Search "Diematic Solar"
- **Modbus Documentation**: Voir `docs/resources/`
- **De Dietrich/Diematic**: https://www.dedietrich.com/

## ✏️ Contribuer à la Documentation

Quand ajouter de la documentation:

- **Guide utilisateur/installation** → `docs/guides/`
- **Spécification technique** → `docs/technical/`
- **Ressource externe/PDF** → `docs/resources/`
- **Notes de version** → `docs/CHANGELOG_*.md`
- **Résumé implémentation** → `docs/IMPLEMENTATION_SUMMARY.md`

## 📞 Support

Pour des questions:
1. Vérifier d'abord la documentation pertinente
2. Consulter les guides spécifiques au sujet
3. Ouvrir une issue GitHub si problème non résolu

---

**Last Updated**: December 14, 2024 (v1.2.0)
**Documentation Index**: [docs/guides/DOCUMENTATION_INDEX.md](guides/DOCUMENTATION_INDEX.md)
