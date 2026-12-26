# Gestion Stock

Une application web de gestion de stock réalisée avec Flask. Elle permet à une entreprise ou à une boutique de gérer ses produits, ses catégories, ses fournisseurs, ses mouvements de stock, ses utilisateurs et ses boutiques depuis une interface en français.

## Fonctionnalités

- Gestion de plusieurs boutiques
- Affectation d'un vendeur à chaque boutique
- Gestion des utilisateurs et des rôles
- Authentification, modification du mot de passe et récupération du compte
- Gestion des catégories
- Gestion des fournisseurs
- Gestion des produits avec référencement, prix d'achat, prix de vente, stock minimum et objectif de réapprovisionnement
- Enregistrement des entrées et sorties de stock
- Recherche de produits, catégories et fournisseurs
- Archivage et restauration des produits et des boutiques
- Suppression contrôlée de certaines données par mot de passe
- Interface responsive basée sur Bootstrap

## Rôles disponibles

L'application crée automatiquement trois rôles :

| Rôle | Autorisations principales |
| --- | --- |
| `admin` | Gestion des boutiques, des utilisateurs, des paramètres et des données de stock |
| `superviseur` | Consultation des utilisateurs |
| `vendeur` | Gestion des données de stock des boutiques qui lui sont affectées |

Lors du premier démarrage, l'application crée également :

- Un utilisateur administrateur : `admin@default.com`
- Un mot de passe administrateur : `admin`
- Une boutique : `Ma Boutique`

**Important :** changez immédiatement ces identifiants après la première connexion. L'identifiant et le mot de passe par défaut ne doivent jamais être utilisés en production.

## Technologies utilisées

- Flask
- Flask-SQLAlchemy
- Flask-Migrate / Alembic
- Flask-Security-Too
- Flask-Babel
- SQLAlchemy
- SQLite (un autre moteur compatible avec SQLAlchemy est possible)
- Bootstrap
- Font Awesome

## Architecture du projet

```text
Gestion-Stock/
├── app/
│   ├── blueprints/          # Routes organisées par fonctionnalités
│   │   ├── main/            # Accueil, compte, boutiques et utilisateurs
│   │   └── store/           # Boutiques, produits, catégories, fournisseurs, mouvements
│   ├── models/              # Modèles SQLAlchemy
│   ├── static/              # CSS, JavaScript, polices et images
│   ├── templates/           # Modèles HTML Jinja
│   ├── __init__.py          # Fabrique d'application Flask
│   ├── config.py            # Configuration via les variables d'environnement
│   └── extensions.py        # Extensions Flask initialisées
├── instance/
│   └── gestion_stock.db     # Base SQLite générée après la migration
├── migrations/              # Migrations Alembic
├── .env.exemple             # Exemple de variables d'environnement
├── requirements.txt         # Dépendances Python
└── run.py                   # Point d'entrée de l'application
```

## Prérequis

- Python 3.10 ou une version supérieure
- `pip`

## Installation

### 1. Cloner le projet

```bash
git clone https://github.com/Programmeur-Community/Gestion-Stock
```

```bash
cd Gestion-Stock
```

### 2. Créer un environnement virtuel

```bash
python -m venv venv
```

Activez l'environnement virtuel :

- Sous Windows :

  ```powershell
  ./venv/Scripts/activate
  ```

- Sous macOS/Linux :

  ```bash
  source .venv/bin/activate
  ```

### 3. Installer les dépendances

```bash
python -m pip install -r requirements.txt
```

### 4. Configurer les variables d'environnement

Copiez le fichier d'exemple (Powershell) :

```powershell
Copy-Item .env.exemple .env
```

Puis ouvrez `.env` et renseignez les trois variables :

```dotenv
FLASK_SECRET_KEY=une_cle_secrete_longue_et_aleatoire
SECURITY_PASSWORD_SALT=un_sel_unique_long_et_aleatoire
DATABASE_URI=sqlite:///gestion_stock.db
```

Pour SQLite, `sqlite:///gestion_stock.db` utilise la base située dans le dossier `instance/`. Il est également possible d'utiliser une autre URL SQLAlchemy, par exemple PostgreSQL ou MySQL.

Pour générer des valeurs aléatoires avec Python :

```bash
python -c "import secrets; print(secrets.token_hex())"
```

Exécutez cette commande deux fois afin d'obtenir une clé secrète et un sel différents.

La configuration lit les variables suivantes :

| Variable | Utilisation |
| --- | --- |
| `FLASK_SECRET_KEY` | Signature des sessions Flask |
| `SECURITY_PASSWORD_SALT` | Sécurisation des fonctions Flask-Security |
| `DATABASE_URI` | URL de connexion SQLAlchemy |

## Initialiser ou mettre à jour la base de données

Au premier démarrage, `create_app()` appelle `db.create_all()` et crée les tables nécessaires ainsi que les données initiales.

Le projet contient aussi des migrations Alembic. Pour les appliquer explicitement :

```bash
$env:FLASK_APP = "run.py"
flask db upgrade
```

Pour créer une nouvelle migration après une modification des modèles :

```bash
flask db migrate -m "Description de la modification"
flask db upgrade
```

Si vous souhaitez repartir avec une nouvelle base SQLite locale, sauvegardez puis supprimez uniquement le fichier `instance\gestion_stock.db` avant de relancer l'application.

## Démarrer l'application

Avec l'environnement virtuel activé :

```bash
python run.py
```

Puis ouvrez :

```text
http://127.0.0.1:5000
```

Vous pouvez aussi utiliser le serveur Flask :

```bash
flask run --debug
```

## Première connexion

La première connexion utilise les identifiants créés automatiquement :

- Adresse : `admin@default.com`
- Mot de passe : `admin`

La page de connexion fournit également les fonctions de récupération de mot de passe et de changement d'identifiants selon la configuration.

## Utilisation

Après connexion :

1. Ouvrez une boutique depuis la page d'accueil.
2. Configurez ses produits, catégories, fournisseurs et paramètres.
3. Affectez un vendeur à la boutique si nécessaire.
4. Enregistrez les mouvements d'entrée ou de sortie depuis la section Mouvements de stock.
5. Consultez la vue d'ensemble pour les données récentes de la boutique.

Les actions sensibles peuvent demander le mot de passe de l'utilisateur connecté.

## Commandes utiles

Afficher les routes enregistrées :

```bash
flask routes
```

Mettre à jour la base :

```bash
flask db upgrade
```

Lancer avec le mode Flask en développement :

```bash
$env:FLASK_APP = "run.py"
$env:FLASK_ENV = "development"
flask run --debug
```

---

## Auteur

- [**Programmeur**](https://www.programmeur-community.com/)

Pour tout contact ou besoin de collaboration, cliquez [ici](https://www.programmeur-community.com/contact).

### Rejoinez-nous

- Facebook : [ici](https://web.facebook.com/profile.php?id=61555138603557)
