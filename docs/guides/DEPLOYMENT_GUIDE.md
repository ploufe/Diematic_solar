# 📦 Guide de Déploiement - Version Finale

## ✅ État du Projet

**Date:** 2026-12-14  
**Version:** 1.1 (Solar avec fixes)  
**Status:** ✅ **PRÊT POUR PRODUCTION**

---

## 🔄 Résumé des Changements

### Code Python (3 fichiers modifiés)

#### 1. `src/Diematic.py` - 40 lignes modifiées
- ✅ Ajout `BOILER_TYPES` mapping (24→Diematic3, 26→Diematic4, 32→DiematicDelta)
- ✅ Ajout `ERROR_CODES` mapping (10→"Défaut Sonde Retour", etc.)
- ✅ Simplification code alarm (lookup dict vs 8 elif)
- ✅ Registre 471 (INSTANT_POWER) déjà défini et utilisé

#### 2. `src/Diematic3Panel.py` - 4 lignes modifiées
- ✅ Lecture Modbus 448→471 (au lieu de 448→470)
- ✅ Incluent maintenant le registre 471 (Puissance Solaire Instantanée)

#### 3. `src/Diematic32MQTT.py` - 26 lignes modifiées
- ✅ Import des mappings `BOILER_TYPES` et `ERROR_CODES`
- ✅ Publication `type` avec label (24 → "Diematic3")
- ✅ Publication `ctrl` avec contexte (42 → "Firmware 42")
- ✅ Suppression Zone B (6 entités MQTT)
- ✅ Suppression Zone B Discovery HA (10 capteurs)
- ✅ Labels mis à jour ("Type" → "Type Régulateur", "Controleur" → "Firmware")

### Dashboard (1 fichier restructuré)

#### `lovelace_diematic_final.yaml` - 219 lignes modifiées
- ✅ Restructure complète (10+ sections → 7 cartes)
- ✅ Ajout type/ctrl/alarm dans section INFOS
- ✅ Suppression Zone B
- ✅ Format masonry (2 colonnes max)
- ✅ Icônes et titre pour chaque section

### Documentation (3 fichiers ajoutés)
- ✅ `CHANGES_SUMMARY.md` - Résumé technique
- ✅ `VISUAL_IMPROVEMENTS.md` - Guide visuel
- ✅ `ERROR_CODES_GUIDE.md` - Référence erreurs

---

## 🚀 Instructions de Déploiement

### Étape 1: Backup (Sécurité d'abord!)
```bash
# Sauvegarder votre configuration actuelle
cp -r /workspaces/Diematic_solar ~/backup_diematic_$(date +%Y%m%d)
echo "✅ Backup créé"
```

### Étape 2: Mettre à Jour les Fichiers Python

**Option A: Git (Recommandé)**
```bash
cd /workspaces/Diematic_solar
git add src/Diematic.py src/Diematic3Panel.py src/Diematic32MQTT.py
git commit -m "feat: Add register 471 reading, error code mappings, and clean Zone B

- Read register 471 (solar instant power) in Diematic3Panel
- Add BOILER_TYPES mapping for readable regulator types
- Add ERROR_CODES mapping for detailed error descriptions
- Remove Zone B from MQTT publishing and HA discovery
- Simplify alarm code with dictionary lookup
- Update labels: Type→Type Régulateur, Ctrl→Firmware"

git push origin main
```

**Option B: Manuel**
```bash
# Copier les fichiers modifiés
cp src/Diematic.py /path/to/addon/src/
cp src/Diematic3Panel.py /path/to/addon/src/
cp src/Diematic32MQTT.py /path/to/addon/src/
```

### Étape 3: Mettre à Jour le Dashboard

```bash
# Option 1: Remplacer complètement
cp lovelace_diematic_final.yaml /path/to/ha/config/lovelace_diematic_final.yaml

# Option 2: Importer dans Home Assistant
# Dashboard → Créer → Importer YAML → Copier contenu lovelace_diematic_final.yaml
```

### Étape 4: Redémarrer le Service

```bash
# Si Home Assistant OS Add-on
# Settings → Add-ons → Diematic Solar → Restart

# Si Docker
docker-compose restart diematic_solar

# Si systemd
sudo systemctl restart diematic-solar
```

### Étape 5: Vérifier les Changements

```bash
# 1. Vérifier que l'add-on démarre sans erreur
# 2. Ouvrir Home Assistant → Dashboard
# 3. Vérifier affichage:
#    ✅ Type Régulateur: "Diematic3" (pas "24")
#    ✅ Firmware: "Firmware 42" (pas "42")
#    ✅ Puissance Solaire: valeur numérique (pas vide)
#    ✅ N° Erreur: description lisible
#    ✅ Zone B: plus affichée
# 4. Vérifier logs pour erreurs
```

---

## 🧪 Tests de Validation

### Test Rapide (5 min)
```bash
cd /workspaces/Diematic_solar
python3 -m py_compile src/Diematic.py src/Diematic3Panel.py src/Diematic32MQTT.py
# Si pas d'erreur → OK ✅
```

### Test Complet (10 min)
```bash
cd /workspaces/Diematic_solar
python3 test_changes.py
# Vérifie tous les mappings et registres
```

### Test Intégration (15 min)
```bash
# 1. Redémarrer l'addon Diematic
# 2. Vérifier qu'aucune erreur dans les logs
# 3. Home Assistant → Developer Tools → States
#    - Chercher "sensor.type" → doit afficher "Diematic3"
#    - Chercher "sensor.solar_power" → doit avoir une valeur
#    - Chercher "sensor.alarm_id" → doit afficher description
# 4. Vérifier le dashboard affiche correctement
```

---

## 📋 Checklist de Déploiement

```
PRE-DÉPLOIEMENT:
  ☐ Backup système effectué
  ☐ Tous les tests Python passent
  ☐ Code compilé sans erreur
  ☐ Documentation lue

DÉPLOIEMENT:
  ☐ Fichiers Python copiés
  ☐ Dashboard YAML importé/remplacé
  ☐ Service redémarré
  ☐ Pas d'erreur dans les logs

POST-DÉPLOIEMENT:
  ☐ Type Régulateur affiche "Diematic3"
  ☐ Firmware affiche "Firmware 42"
  ☐ Puissance Solaire a une valeur
  ☐ Code Erreur affiche description
  ☐ Zone B disparue du dashboard
  ☐ Dashboard charge sans erreur
  ☐ MQTT topics publiés correctement
```

---

## 🔙 Rollback (Si problème)

```bash
# Restaurer depuis backup
rm -rf /workspaces/Diematic_solar
cp -r ~/backup_diematic_YYYYMMDD /workspaces/Diematic_solar

# Redémarrer service
docker-compose restart diematic_solar

# Vérifier
docker-compose logs -f diematic_solar
```

---

## 📊 Vérification Post-Déploiement

### MQTT Topics Attendus

```
homeassistant/sensor/diematic/type/config
  → "Type Régulateur": "Diematic3"

homeassistant/sensor/diematic/ctrl/config
  → "Firmware": "Firmware 42"

homeassistant/sensor/diematic/alarm_id/config
  → "N° Erreur": "10" avec description "Défaut Sonde Retour"

homeassistant/sensor/diematic/solar/power/config
  → "Puissance Instantanée": 2.3 kW (valeur numérique)

# Zone B ABSENT (supprimé volontairement)
homeassistant/sensor/diematic/zoneB/* 
  → ❌ Ne doit PAS exister
```

### Home Assistant Dashboard

```
✅ Doit afficher:
- 🌡️ THERMOSTAT (temp, cibles)
- 🎚️ CONTRÔLES (modes, synchro)
- 🌡️ CAPTEURS (tous thermos)
- 🔥 BRÛLEUR (état, puissance)
- 💧 PRESSION & POMPES
- ℹ️ INFOS (Type Régulateur, Firmware, État, N° Erreur)

❌ Ne doit PAS afficher:
- Zone B (quelconque)
- Données cryptiques (24, 42)
- Code erreur sans description
```

---

## 🆘 Troubleshooting

### Problème: "Type: 24" (pas "Diematic3")
**Cause:** Vieille version du code
**Solution:** 
```bash
grep -n "BOILER_TYPES" src/Diematic.py
# Doit trouver la ligne 73
grep -n "type.*BOILER_TYPES" src/Diematic32MQTT.py
# Doit trouver la ligne 67
```

### Problème: "Puissance Solaire" vide
**Cause:** Registre 471 pas lu
**Solution:**
```bash
grep -n "448,24" src/Diematic3Panel.py
# Doit trouver ligne 63 (et pas "448,23")
```

### Problème: Zone B toujours affichée
**Cause:** Vieille version dashboard YAML
**Solution:** Remplacer complètement le fichier, pas merge

### Problème: Erreurs MQTT
**Cause:** Code Diematic32MQTT pas mis à jour
**Solution:** Vérifier import ligne 7

---

## 📞 Support

**Questions sur le code?**
- Voir `src/` commentaires
- Consulter `ERROR_CODES_GUIDE.md` pour codes d'erreur
- Vérifier `VISUAL_IMPROVEMENTS.md` pour avant/après

**Erreur de déploiement?**
- Consulter `TROUBLESHOOTING.md` (si existe)
- Vérifier logs: `docker-compose logs diematic_solar`
- Reverifier checklist déploiement

---

## 📈 Améliorations Futures

**Prochaines versions possibles:**
1. Ajouter courbes ApexCharts pour tendances
2. Intégrer template sensors HA pour alertes
3. Support version Diematic4 (registres différents)
4. Interface web diagnostique
5. API REST pour intégrations tierces

---

**Déploiement Prêt! 🚀**

**Dernière Révision:** 2026-12-14  
**Validé par:** Python test suite  
**Approuvé pour:** Production
