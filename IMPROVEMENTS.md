# Plan d'Amélioration - Logs et Dashboard

## 🔴 Problème 1 : Logs Pollués par Erreurs CRC

### Problème Actuel
- Environ **5-6 erreurs CRC par 1-2 secondes** saturent les logs
- Messages: `READ_ANALOG_HOLDING_REGISTERS frame CRC error`
- Impact: Les vrais problèmes sont masqués

### Causes Possibles
1. **Problème de communication Modbus TCP/RS485** (câblage, vitesse baud, isolation)
2. **Conversion RS485 défectueuse** (timeout, tampons pleins)
3. **Charge réseau excessive**
4. **Désynchronisation maître-eslave**

### Solutions à Implémenter

#### 1. **Rate Limiting des Erreurs CRC** (court terme)
```python
# Implémenter un compteur dans DDModbus
- Limiter le logging à 1 message par 10 erreurs CRC
- Afficher: "X CRC errors since last report"
- Réduira le bruit log de ~90%
```

#### 2. **Améliorer le Diagnostic** (court terme)
```python
# Ajouter contexte aux erreurs
- Logging.debug() pour chaque tentative
- Compteur d'erreurs consécutives
- Signal quand la synchro est rétablie
```

#### 3. **Amélioration de la Robustesse Modbus** (moyen terme)
```python
# Gérer les buffer pleins
- Augmenter timeouts graduellement
- Nettoyer les buffer avant chaque transaction
- Implémenter un circuit breaker
```

---

## 🟡 Problème 2 : Dashboard Non-Lisible

### Problème Actuel
- Trop de capteurs dans une vue plate
- Paramètres sans organisation logique
- Certains paramètres sont "inconnus" (pas de description)
- Vue mélange zones chauffage et production ECS

### Paramètres Actuels Identifiés

#### ✅ Chaudière & Général
- Horloge, Type, Contrôleur
- Température extérieure
- Température chaudière / Cible / Retour
- Pression eau, Puissance, Vitesse ventilateur
- Fumées, Courant ionisation
- État brûleur, Impulsions brûleur
- Alerte/Erreur

#### ✅ Production ECS (Eau Chaude Sanitaire)
- Mode ECS
- Température ECS
- Pompe ECS

#### ✅ Solaire ☀️
- Température capteur solaire
- Température ballon solaire  
- Puissance instantanée

#### ✅ Chauffage (Zones A, B, C)
- Température zone
- Mode zone (Jour/Nuit/Antigel)
- Pompe zone
- Température calculée (C)
- Température départ (C)

#### ❓ Paramètres Potentiellement Manquants
- Température cible jour/nuit/antigel pour chaque zone
- Synchronisme horloge (drift counter)
- État pompe circulation
- Puissance pompe chauffage
- Consommation impulsions

### Solutions Dashboard

#### 1. **Restructurer Home Assistant**
```
Sections principales:
├── 📊 Chaudière (État général, Alerte)
├── 🔥 Brûleur (Puissance, État, Diagnostic)
├── 🌡️  Production ECS
│   ├── Mode, Température, Pompe
│   └── Cible jour/nuit/antigel
├── ☀️ Chauffage Solaire
│   ├── Capteurs, Ballon
│   └── Puissance
├── 🏠 Zones Chauffage
│   ├── Zone A
│   ├── Zone B  
│   └── Zone C (expandable)
└── 📈 Diagnostic Modbus
    ├── Erreurs CRC (compteur)
    ├── Synchro
    └── Last Update
```

#### 2. **Ajouter Paramètres Manquants**
Identifier dans le code les registres Modbus non publiés:
- Consommation jour/nuit/antigel
- Température calculée zones A/B
- États pompe avec puissance
- Compteurs drift

#### 3. **Ajouter Descriptions**
Chaque capteur devrait avoir:
- Nom lisible
- Icône appropriée
- Plage normale de valeurs
- Alerte si hors limites

---

## 🔧 Implémentation

### Phase 1: Réduire Bruit Logs (1h)
- [ ] Implémenter rate limiting CRC dans `DDModbus.py`
- [ ] Tester avec logs en production
- [ ] Documenter les nouvelles métriques

### Phase 2: Améliorer Dashboard (2h)
- [ ] Identifier paramètres manquants dans Modbus
- [ ] Ajouter capteurs manquants à `Diematic32MQTT.py`
- [ ] Mettre en place groupes dans Home Assistant

### Phase 3: Robustesse Modbus (4h)
- [ ] Implémenter nettoyage buffer proactif
- [ ] Ajouter circuit breaker
- [ ] Tester sur durée (24h+)

---

## 📊 Checklist Capteurs

### Chaudière Générale
- [x] Date/Heure
- [x] Type de régulateur
- [x] Numéro contrôleur  
- [x] Température extérieure
- [x] Température chaudière
- [x] Pression eau
- [x] Alerte/N° erreur
- [ ] ?

### Brûleur
- [x] État (Marche/Arrêt)
- [x] Puissance (%)
- [x] Vitesse ventilateur (RPM)
- [x] Température fumées
- [x] Courant ionisation
- [x] Impulsions brûleur
- [x] Heures fonctionnement
- [ ] Modulation % ?

### Production ECS
- [x] Mode (Auto/Jour/Nuit/Antigel)
- [x] Température eau chaude
- [x] État pompe
- [ ] Température cible ?
- [ ] Consommation jour/nuit ?

### Chauffage Solaire
- [x] Température capteur
- [x] Température ballon
- [x] Puissance instantanée
- [ ] Énergie cumulée jour ?
- [ ] État circulateur solaire ?

### Zones Chauffage (A, B, C)
- [x] Température zone
- [x] Mode (Jour/Nuit/Antigel)
- [x] État pompe
- [x] Température calculée (C seulement)
- [x] Température départ (C seulement)
- [ ] Température cible jour ?
- [ ] Température cible nuit ?
- [ ] Température antigel ?
- [ ] Modulation pompe % ?
- [ ] Thermovalve % ?

### Diagnostic
- [ ] Compteur erreurs CRC
- [x] État synchro Modbus
- [ ] Nombre tentatives READ
- [ ] Temps dernier UPDATE

