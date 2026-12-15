# 🧪 Testing Guide - Validation des Changements

Après déploiement, valider que tous les changements fonctionnent correctement.

---

## ✅ TEST 1: Exception Handling (Service Shutdown)

### Objectif
Vérifier que le service peut s'arrêter proprement avec SIGTERM.

### Avant (Problème)
```bash
docker stop <container>
# Service ignore le signal, timeout de 10s, puis SIGKILL
```

### Après (Corrigé)
```bash
# Dans le container
ps aux | grep Diematic32MQTT  # Noter le PID

# Envoyer SIGTERM
kill -15 <PID>

# Vérifier les logs
tail -f logs/diematic_solar.log
# Devrait voir: "Stopped by SIGTERM" ou "Stopped"

# Vérifier que le service s'arrête rapidement (< 2s)
```

### Expected Output
```
2026-12-15 XX:XX:XX - __main__ - CRITICAL - Stopped by KeyboardInterrupt
```

---

## ✅ TEST 2: enable_circuit_c Configuration

### Objectif
Vérifier que enable_circuit_c est maintenant configurable et utilisé.

### Vérification 1: Config est lue
```bash
# Vérifier run.sh
grep "enable_circuit_c" /app/run.sh
# Output: enable_circuit_c=$(bashio::config 'enable_circuit_c')

# Vérifier config.yaml
grep "enable_circuit_c" /app/conf/Diematic32MQTT.conf  
# Output: enable_circuit_C: false (ou true selon config)
```

### Vérification 2: Logs montrent la config
```bash
docker logs <container> | grep -i "enable_circuit_C"
# Should see: enable_circuit_C: false (default) ou true (if configured)
```

### Vérification 3: Home Assistant UI
- Ouvrir: Home Assistant Settings → Devices & Services → MQTT
- Chercher l'appareil "Diematic3" 
- Chercher l'option "enable_circuit_C" dans les paramètres
- ✅ Devrait être présent maintenant

### Expected Behavior
- Si `enable_circuit_c: false` → Zone C ignorée
- Si `enable_circuit_c: true` → Zone C inclue dans les lectures/écritures

---

## ✅ TEST 3: serial_device Suppression

### Objectif
Vérifier que serial_device n'est plus dans la config (jamais utilisé).

### Vérification 1: Config propre
```bash
grep "serial_device" /app/conf/Diematic32MQTT.conf
# Should FAIL (no match) ✅

grep "SERIAL_DEVICE" /app/run.sh  
# Should FAIL (no match) ✅
```

### Vérification 2: Code ne le cherche pas
```bash
grep -r "serial_device\|SERIAL_DEVICE" /app/src/
# Should FAIL (no match) ✅
```

### Expected Behavior
- Config.yaml ne mentionne plus serial_device
- run.sh ne tente plus de le lire
- Python code jamais ne le cherche

---

## ✅ TEST 4: solar_enabled Implementation

### Objectif
Vérifier que solar_enabled est maintenant utilisé pour contrôler les données solaires.

### Setup Test
```bash
# Modifier config.yaml de l'addon Home Assistant:
# Solar Enabled: false

# Redémarrer l'addon
```

### Vérification 1: Logs montrent le paramètre
```bash
docker logs <container> | grep "Solar Enabled"
# Output: Solar Enabled: False
```

### Vérification 2: Données solaires absentes
```bash
mosquitto_sub -h <broker> -p 1883 -t "home/heater/boiler/solar/#"
# Should show NOTHING

# Or check MQTT messages count
mosquitto_sub -h <broker> -t "home/heater/boiler/solar/+" | wc -l
# Should stay at 0
```

### Vérification 3: HA Discovery
```bash
mosquitto_sub -h <broker> -t "homeassistant/sensor/*/config" | grep solar
# If solar_enabled=false: Should show NOTHING
# If solar_enabled=true: Should show 3 sensors (temp, boiler_temp, power)
```

### Expected Behavior

#### Avec solar_enabled=true
```json
Publish :home/heater/boiler/solar/temp 45.3
Publish :home/heater/boiler/solar/boilerTemp 55.2
Publish :home/heater/boiler/solar/power 2.1
```

#### Avec solar_enabled=false
```
(Nothing published)
(No HA discovery messages)
```

---

## ✅ TEST 5: Dead Code Removal (TOREMOVE)

### Objectif
Vérifier qu'aucune ligne TOREMOVE reste dans le code.

### Vérification
```bash
grep -r "TOREMOVE" /app/src/
# Should FAIL (no match) ✅

echo "✅ Dead code cleaned"
```

---

## ✅ TEST 6: Exception Handling BaseException → Exception

### Objectif
Vérifier que les exceptions sont correctement traitées (sans capturer KeyboardInterrupt/SystemExit).

### Vérification 1: Pas de BaseException
```bash
grep -r "BaseException" /app/src/
# Should FAIL (no match) ✅
```

### Vérification 2: Test réel
```bash
# Générer une exception (ex: déconnecter le réseau Modbus)
# Le service devrait:
# 1. Logger l'erreur correctement
# 2. Continuer à fonctionner (reconnexion auto)
# 3. Ne pas capturer les signaux système

tail -f /app/logs/diematic_solar.log
# Devrait voir: "ERROR ..." ou "EXCEPTION ..." sans "SystemExit caught"
```

---

## 📋 Checklist Finale

Avant de considérer le déploiement comme valide:

- [ ] Service s'arrête proprement avec SIGTERM (< 2s)
- [ ] enable_circuit_c visible dans Home Assistant UI
- [ ] enable_circuit_c peut être configurable
- [ ] serial_device n'existe plus dans la config
- [ ] solar_enabled=false supprime les données solaires
- [ ] solar_enabled=true affiche les données solaires
- [ ] Pas de messages "TOREMOVE" dans les logs
- [ ] Les exceptions sont correctement loggées
- [ ] Les registres solaires 469/470 sont documentés en code
- [ ] Pas d'erreurs Python au démarrage

---

## 🚨 Troubleshooting

### Problème: "enable_circuit_c not found in config"
```bash
# Solution: Vérifier que run.sh a été mis à jour
grep "enable_circuit_c" /app/run.sh
# Doit retourner une ligne
```

### Problème: Solar data toujours publiée même avec solar_enabled=false
```bash
# Solution: Vérifier la variable globale en code
grep -n "global solarEnabled" /app/src/Diematic32MQTT.py

# Doit être à:
# - Ligne ~16 (declaration)
# - Ligne ~375 (dans le block config)
```

### Problème: Service ne s'arrête pas proprement
```bash
# Solution: Vérifier que BaseException → Exception
grep "except Exception" /app/src/Diematic32MQTT.py
# Devrait retourner ~4 lignes

grep "BaseException" /app/src/Diematic32MQTT.py
# Devrait retourner RIEN
```

---

## 📝 Notes

- Les tests doivent être exécutés après chaque redémarrage du service
- Documenter les résultats pour traçabilité
- En cas d'échec, comparer avec `diematic_solar/src/*.py` vs `src/*.py`
