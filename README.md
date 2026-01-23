# Bibliothèque Municipale - Système de Gestion

Application Django complète pour la gestion d'une bibliothèque municipale.

## Fonctionnalités

- **Gestion des livres** : Catalogue complet avec recherche, filtres et pagination
- **Gestion des auteurs** : Fiches auteurs avec bibliographie
- **Gestion des emprunts** : Création, suivi et retour des emprunts
- **Gestion des retards** : Calcul automatique des pénalités
- **Tableau de bord** : Statistiques et indicateurs de performance
- **Export CSV** : Export du catalogue au format CSV
- **Interface d'administration** : Administration Django personnalisée

## Technologies

- **Framework** : Django 4.2+
- **Base de données** : SQLite (développement)
- **CSS** : Tailwind CSS (CDN)
- **Python** : 3.10+

## Installation

### 1. Cloner le projet

```bash
git clone <repository-url>
cd library_project
```

### 2. Créer un environnement virtuel

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

### 3. Installer les dépendances

```bash
pip install -r requirements.txt
```

### 4. Appliquer les migrations

```bash
python manage.py migrate
```

### 5. Créer un superutilisateur

```bash
python manage.py createsuperuser
```

### 6. (Optionnel) Peupler la base de données

```bash
python manage.py populate_db
```

### 7. Lancer le serveur

```bash
python manage.py runserver
```

L'application est accessible à : http://127.0.0.1:8000/

## URLs Principales

| URL | Description |
|-----|-------------|
| `/` | Page d'accueil |
| `/books/` | Liste des livres |
| `/books/<id>/` | Détail d'un livre |
| `/books/search/` | Recherche avancée |
| `/authors/` | Liste des auteurs |
| `/authors/<id>/` | Détail d'un auteur |
| `/loans/` | Liste des emprunts actifs |
| `/loans/new/` | Nouvel emprunt |
| `/loans/<id>/return/` | Retourner un livre |
| `/loans/overdue/` | Emprunts en retard |
| `/dashboard/` | Tableau de bord |
| `/admin/` | Administration Django |

## Structure du Projet

```
library_project/
├── library_project/          # Configuration Django
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── library/                  # Application principale
│   ├── management/
│   │   └── commands/
│   │       └── populate_db.py
│   ├── migrations/
│   ├── templates/library/
│   │   ├── base.html
│   │   ├── books/
│   │   ├── authors/
│   │   ├── loans/
│   │   └── pages/
│   ├── templatetags/
│   │   └── library_tags.py
│   ├── admin.py
│   ├── apps.py
│   ├── forms.py
│   ├── models.py
│   ├── signals.py
│   ├── urls.py
│   ├── validators.py
│   ├── views.py
│   └── tests.py
├── media/                    # Fichiers uploadés
├── static/                   # Fichiers statiques
├── manage.py
├── requirements.txt
└── README.md
```

## Modèles de Données

### Category
- Nom et description de la catégorie
- Image optionnelle

### Author
- Informations personnelles (nom, prénom, nationalité)
- Dates de naissance et décès
- Biographie et site web
- Photo optionnelle

### Book
- Informations bibliographiques (titre, ISBN, année, éditeur)
- Relation avec auteur et catégorie
- Gestion du stock (exemplaires disponibles/total)
- Description et image de couverture

### Loan
- Relation avec le livre emprunté
- Informations emprunteur
- Dates d'emprunt, retour prévu et effectif
- Statut (actif, retourné, en retard)

## Règles Métier

- **Durée d'emprunt** : 14 jours
- **Maximum par usager** : 5 emprunts actifs
- **Pénalité de retard** : 0.50 EUR par jour
- **Format carte bibliothèque** : BIB-XXXXXX

## Tests

Exécuter les tests unitaires :

```bash
python manage.py test library
```

## Administration

L'interface d'administration Django est personnalisée avec :
- Actions groupées (marquer retourné, prolonger)
- Filtres et recherche avancée
- Inlines pour les emprunts et livres
- Affichage des pénalités et disponibilités

## Configuration

### Variables de configuration (settings.py)

```python
LOAN_DURATION_DAYS = 14      # Durée d'emprunt en jours
MAX_LOANS_PER_USER = 5       # Limite d'emprunts par usager
PENALTY_PER_DAY = 0.50       # Pénalité journalière (EUR)
```

## Licence

Ce projet est sous licence MIT.
