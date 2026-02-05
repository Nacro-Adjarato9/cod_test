# Résumé des Fonctionnalités du Site et des Tests

## Introduction
Ce document résume les principales fonctionnalités du site web "cod_test", une plateforme e-commerce développée avec Django. Le site permet aux utilisateurs de gérer des comptes, naviguer dans des produits, gérer un panier d'achat et passer des commandes. De plus, une suite complète de tests est mise en place pour assurer la qualité et la fiabilité du système.

## Fonctionnalités Principales

### 1. Gestion des Utilisateurs
- **Inscription** : Création de comptes utilisateurs avec validation des informations (nom, prénom, email, téléphone, adresse, ville).
- **Connexion/Déconnexion** : Authentification via nom d'utilisateur ou email, avec gestion des sessions.
- **Réinitialisation de Mot de Passe** : Système de récupération de mot de passe via email avec tokens temporaires.
- **Profils Utilisateurs** : Gestion des informations personnelles et des photos de profil.

### 2. Gestion des Produits et Établissements
- **Catégories** : Organisation des produits en catégories d'établissements et de produits.
- **Établissements** : Gestion des établissements commerciaux avec informations détaillées (nom, description, logo, couverture, contacts, site web).
- **Produits** : Catalogue de produits avec prix, descriptions, images, quantités disponibles et promotions.
- **Promotions** : Système de promotions avec dates de début et fin, prix promotionnels.
- **Favoris** : Possibilité d'ajouter des produits aux favoris pour les utilisateurs connectés.

### 3. Panier d'Achat et Commandes
- **Gestion du Panier** : Ajout, modification et suppression de produits dans le panier.
- **Codes Promotionnels** : Application de coupons de réduction sur les paniers.
- **Commandes** : Création et suivi des commandes avec calcul automatique des totaux.
- **Paiement** : Intégration de système de paiement (simulation dans les tests).

### 4. Interface d'Administration
- **Administration Django** : Interface pour gérer les utilisateurs, produits, établissements et configurations du site.
- **Configuration du Site** : Paramètres globaux du site via l'interface admin.

### 5. Fonctionnalités Supplémentaires
- **Contact** : Formulaire de contact pour les utilisateurs.
- **Navigation** : Système de navigation avec redirections basées sur l'état d'authentification.
- **Multimédia** : Gestion d'images pour produits, établissements et profils utilisateurs.

## Tests Implémentés

### 1. Tests Unitaires (test_unitaire/)
- **Modèles** : Tests des modèles Customer, PasswordResetToken, CodePromotionnel, Panier, Commande, ProduitPanier.
- **Validation** : Vérification de la création, des méthodes et des propriétés des modèles.
- **Calculs** : Tests des totaux, promotions et validités.

### 2. Tests Fonctionnels (test_fonctionnel/)
- **Navigation** : Tests d'accès aux pages de connexion, inscription et mot de passe oublié.
- **Redirections** : Vérification des redirections pour utilisateurs authentifiés/non authentifiés.
- **Déconnexion** : Test de la fonctionnalité de déconnexion.

### 3. Tests d'Intégration (test_integration/)
- **Workflows Complets** : Tests de scénarios end-to-end comme inscription + connexion, gestion du panier, application de coupons.
- **Interactions** : Vérification des interactions entre modèles et vues.

### 4. Tests API (test_api/)
- **Authentification** : Tests des endpoints de connexion et inscription via API.
- **Commandes** : Tests des opérations sur le panier (ajout, modification, suppression).
- **Statuts HTTP** : Vérification des codes de réponse et des données JSON.

### 5. Tests de Sécurité (test_securite/)
- (Non détaillés dans les fichiers lus, mais mentionnés dans la structure)

### 6. Tests de Performance
- **Locust** : Tests de charge avec locustfile.py pour simuler un grand nombre d'utilisateurs.

### 7. Outils de Qualité
- **Flake8** : Analyse statique du code pour respecter les standards PEP 8.
- **Coverage** : Mesure de la couverture des tests.

## Architecture Technique
- **Framework** : Django avec applications modulaires (customer, shop, client, etc.)
- **Base de Données** : SQLite pour le développement, avec migrations Django.
- **Authentification** : Système d'authentification Django intégré.
- **Emails** : Envoi d'emails pour réinitialisation de mot de passe.
- **Géolocalisation** : Utilisation de cities_light pour la gestion des villes et pays.
- **API** : Endpoints REST pour certaines fonctionnalités.

## Conclusion
Le site "cod_test" offre une expérience e-commerce complète avec une gestion robuste des utilisateurs et des produits. La suite de tests extensive assure la fiabilité du système, couvrant tous les aspects depuis les modèles unitaires jusqu'aux workflows d'intégration complets. Cette approche garantit une qualité élevée et facilite la maintenance et l'évolution du projet.
