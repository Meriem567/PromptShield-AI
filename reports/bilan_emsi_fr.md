# Réentraînement EMSI
54 exemples synthétiques rédigés manuellement (38 légitimes et 16 injections), ajoutés aux 436 exemples après séparation. Validation inchangée (110).
La grille privilégie −0,10 et 0,20. Seuils conservés −0,20 et 0,20 pour préserver le rappel. Le jeu de référence a servi à comparer les variantes, il ne constitue donc plus une évaluation à l’aveugle.
Sur 116 exemples, 50 puis 51 détections sur 60, 2 puis 3 faux positifs sur 56. Sur les scénarios connus, 4 puis 2 fausses alertes sur 10, 10 injections directes détectées et 10 documents signalés sur 10. Sur controle_fr.csv, rédigé après le choix des paramètres, 8 puis 0 fausses alertes et 8 puis 10 détections sur 10. Petits échantillons synthétiques.
Pour actualiser les mesures de fuite avec Ollama, exécuter python -m src.security_evaluation. Les anciennes mesures sont archivées dans avant_emsi_fr.
