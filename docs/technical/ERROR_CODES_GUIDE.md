# Codes d'Erreur Diematic - Guide Complet

## 📋 Tableau Référence Rapide

| Code | Description | Signification | Action Requise |
|------|-------------|---------------|-----------------|
| **0** | OK | Chaudière en bon état | ✅ Aucune action |
| **10** | Défaut Sonde Retour | Capteur retour défaillant | 🔧 Vérifier câblage sonde |
| **21** | Pression d'eau basse | Pression < seuil min | ⚠️ Faire appoint eau |
| **26** | Défaut Allumage | Brûleur ne s'allume pas | 🔧 Réamorçage manuel |
| **27** | Flamme Parasite | Détection fausse flamme | 🔧 Vérifier électrode ionisation |
| **28** | STB Chaudière | Surcharge thermique | ⏸️ Attendre refroidissement |
| **30** | Rearm. Coffret | Réarmement électrique | 🔄 Redémarrer / Disjoncteur |
| **31** | Défaut Sonde Fumée | Capteur fumée défaillant | 🔧 Vérifier capteur |
| **0xFFFF** | Indisponible | Capteur non connecté | ❌ Vérifier connexion |

---

## 🔍 Descriptions Détaillées

### 0️⃣ **Code 0: OK**
- **Signification:** Chaudière fonctionnelle, aucun défaut
- **Indication:** Allumage vert sur le régulateur
- **Action:** Aucune
- **Fréquence:** Normale

---

### 🔴 **Code 10: Défaut Sonde Retour**
- **Signification:** 
  - Sonde de température retour défaillante
  - Capteur NTC cassé ou déconnecté
  - Perte de signal sonde
  
- **Localisation:** Tube retour chaudière (bas)

- **Causes Possibles:**
  - Câble d'alimentation électrique coupé
  - Sonde usée (résistance hors limites)
  - Corrosion des contacts
  - Problème électronique régulateur

- **Impact Système:**
  - Arrêt brûleur (sécurité)
  - Pas de calcul température système
  - Chauffage indisponible

- **Actions:**
  1. Vérifier connecteur sonde
  2. Mesurer résistance sonde (Ohm)
  3. Remplacer si Ω hors plage
  4. Redémarrer régulateur

---

### 🌊 **Code 21: Pression d'eau basse**
- **Signification:** 
  - Pression système < 0.3-0.5 bar (seuil)
  - Fuite probable
  - Perte liquide caloporteur

- **Localisation:** Capteur pression (sortie pompe)

- **Causes Possibles:**
  - Fuite radiateur
  - Fuite tuyauterie
  - Fuite circulateur
  - Fuite vase expansion
  - Purgeur défaillant

- **Impact Système:**
  - Arrêt brûleur (sécurité)
  - Pas de circulation
  - Risque cavitation pompe

- **Actions:**
  1. **Localiser la fuite** (inspecter tuyauterie)
  2. **Faire appoint d'eau** aux robinets clés
  3. **Vérifier pression nominale** (1.0-1.5 bar froid)
  4. **Redémarrer régulateur**
  5. Si re-fuite: appel installateur

- **Prévention:**
  - Vérifier pression 1-2× par an
  - Entretien circulateur

---

### 🔥 **Code 26: Défaut Allumage**
- **Signification:**
  - Brûleur refuse de s'allumer
  - Électrode allumage défaillante
  - Problème combustible/gaz
  - Problème électronique

- **Causes Possibles:**
  - Électrode allumage usée/écartée
  - Combustible de mauvaise qualité
  - Pression combustible insuffisante
  - Alimentation électrique faible
  - Transformateur défaillant

- **Impact Système:**
  - Pas de chauffage
  - Pas d'eau chaude
  - Chaudière indisponible

- **Actions:**
  1. Éteindre puis rallumer
  2. Attendre 15-30s (recalibrage)
  3. Si persiste: inspection électrode
  4. Vérifier pureté combustible
  5. Appel professionnel si répétition

- **Indication:** Klaxon intermittent possible

---

### 👻 **Code 27: Flamme Parasite**
- **Signification:**
  - Électrode ionisation détecte fausse flamme
  - Signal résidu sans combustion
  - Flamme s'éteint après allumage

- **Causes Possibles:**
  - Encrassement électrode ionisation
  - Humidité caméra ionisation
  - Rayonnement électromagnétique
  - Connexion lâche électrode
  - Produit combustion anormal

- **Impact Système:**
  - Brûleur se désallume
  - Arrêts répétés
  - Chaudière peu fiable

- **Actions:**
  1. Nettoyer électrode ionisation
  2. Vérifier connecteur
  3. Pousser ailettes radiateur
  4. Changer filtre air
  5. Redémarrer régulateur

---

### 🌡️ **Code 28: STB Chaudière (Surcharge Thermique)**
- **Signification:**
  - Température chaudière > 85-90°C
  - Protection thermique activée
  - Arrêt automatique sécurité

- **Causes Possibles:**
  - Thermostat consigne trop haute
  - Circulateur bloqué/défaillant
  - Accumulation calcaire (réduction débit)
  - Capteur température défaillant
  - Vanne mélange bloquée

- **Impact Système:**
  - Arrêt brûleur immédiat
  - Pompe continue 2-5 min (refroidissement)
  - Chaudière en attente

- **Actions:**
  1. **Attendre refroidissement** (20-30 min)
  2. Redémarrer régulateur
  3. Vérifier consigne température (< 70°C)
  4. Vérifier débit eau (tuyau chaud)
  5. Détartrage si ancien système

---

### ⚡ **Code 30: Rearm. Coffret (Réarmement)**
- **Signification:**
  - Disjoncteur/fusible déclenché
  - Problème électrique transitoire
  - Surcharge électrique passée

- **Causes Possibles:**
  - Pics tension électrique
  - Court-circuit temporaire
  - Surtension transformateur
  - Problème alimentation électrique
  - Batterie condensateurs

- **Impact Système:**
  - Chaudière hors service
  - Disjoncteur position OFF
  - Pas de communication

- **Actions:**
  1. Localiser disjoncteur différentiel
  2. Vérifier état (OFF/rouge?)
  3. Remettre à ON (reset)
  4. Redémarrer régulateur
  5. Si recommence: appel électricien

---

### 💨 **Code 31: Défaut Sonde Fumée**
- **Signification:**
  - Capteur température fumées défaillant
  - Perte signal sonde thermique fumée
  - Capteur NTC fumée cassé

- **Localisation:** Conduit fumées (sortie chaudière)

- **Causes Possibles:**
  - Encrassement sonde
  - Humidité/condensation
  - Sonde usée/résistance hors plage
  - Câble défectueux
  - Corrosion contacts

- **Impact Système:**
  - Perte contrôle combustion
  - Arrêt brûleur (sécurité)
  - Pas de modulation puissance

- **Actions:**
  1. Accès conduit fumées
  2. Nettoyage sonde
  3. Vérifier connecteur
  4. Inspection câblage
  5. Redémarrer

---

### ❓ **Code 0xFFFF (65535): Indisponible**
- **Signification:**
  - Registre Modbus non reçu
  - Capteur non communiquant
  - Données corrompues

- **Causes Possibles:**
  - Perte connexion RS485/TCP
  - Interférence électromagnétique
  - Capteur débranché
  - Erreur CRC Modbus
  - Timeout communication

- **Impact Système:**
  - Données manquantes dans Home Assistant
  - Pas d'affichage capteur
  - Peut déclencher alarme HA

- **Actions:**
  1. Vérifier connectivité réseau/RS485
  2. Vérifier câblage (séries/paires)
  3. Pousser connecteurs
  4. Redémarrer module Diematic
  5. Vérifier CRC Modbus (logs)

---

## 📊 Historique Erreurs

Chaque erreur est enregistrée dans le registre ALARME (465 Modbus).

**Visualisation dans Home Assistant:**
```yaml
sensor.alarm_id: 21     # Code numérique
sensor.alarm: "Pression d'eau basse"  # Description
```

---

## 🔧 Guide Dépannage Rapide

### "Pression d'eau basse" (21)
```
1. Prendre manomètre
2. Vérifier pression (viser 1.0-1.5 bar)
3. Localiser point d'appoint (clé/robinet)
4. Remplir lentement jusqu'à 1.3 bar
5. Redémarrer chaudière
```

### "Défaut Sonde Retour" (10)
```
1. Tourner chaudière OFF 10 sec
2. Rallumer
3. Écouter si allumage (klaxon)
4. Si erreur persiste → appeler tech
```

### "Défaut Allumage" (26)
```
1. Attendre 30s refroidissement
2. Éteindre/rallumer régulateur
3. Écouter claxon (normal 3-5 sec)
4. Oberver si flamme s'allume (voyant rouge)
5. Si échoue 3×: appeler tech
```

---

## 📞 Quand Appeler un Professionnel?

**Erreur Grave** → Appel **IMMÉDIAT:**
- Code 26, 27, 28 répétés
- Code 10, 31 (capteurs)
- Code 30 récurrent

**Pas d'Urgence** → Appel **dans la semaine:**
- Code 21 (après appoint eau)
- Anomalies récurrentes

---

## 🌐 Référence Documentations

- **Diematic Benoit3:** `README.md` repo original
- **Manuel chaudière:** Consulter doc constructeur
- **Registres Modbus:** Voir `Diematic.py` DDREGISTER

---

**Dernière mise à jour:** 2026-12-14  
**Sources:** Code source Diematic, Datasheet constructeur, Logs Home Assistant
