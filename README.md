# Migration de données médicales vers MongoDB

Migration automatisée et conteneurisée d'un jeu de données médicales
(CSV → MongoDB), réalisée dans le cadre du parcours Data Engineer
d'OpenClassrooms.

## Contexte

En tant que Data Engineer chez **DataSoluTech**, la mission consiste à
migrer le jeu de données médicales d'un client depuis un fichier CSV vers
une base **MongoDB**, afin de résoudre ses problèmes de scalabilité et de
proposer une solution Big Data scalable horizontalement.

Le projet couvre : la migration automatisée, la conteneurisation avec
Docker, la mise en place d'un système d'authentification et de rôles, et
des tests automatisés d'intégrité des données.

## Architecture

- **MongoDB** : base de données documentaire (conteneur Docker)
- **Migrator** : service Python conteneurisé qui lit, valide et charge le CSV
- **Volumes Docker** : persistance des données MongoDB et montage du CSV

La base `medical_data` contient une collection `admissions`, où chaque
document représente une admission de patient.

### Schéma d'un document

| Champ                | Type      |
|----------------------|-----------|
| Name                 | string    |
| Age                  | int       |
| Gender               | string    |
| Blood Type           | string    |
| Medical Condition    | string    |
| Date of Admission    | date      |
| Doctor               | string    |
| Hospital             | string    |
| Insurance Provider   | string    |
| Billing Amount       | float     |
| Room Number          | string    |
| Admission Type       | string    |
| Discharge Date       | date      |
| Medication           | string    |
| Test Results         | string    |
| Name_search          | string    | (champ ajouté pour la recherche)

### Index créés

Pour optimiser les requêtes fréquentes, quatre index sont créés :
`Name_search`, `Hospital`, `Doctor` et `Insurance Provider`.

## Prérequis

- Docker (avec `docker-compose` et `docker-buildx`)
- Git

Sur Arch Linux :

```bash
sudo pacman -S docker git
sudo pacman -S --asdeps docker-compose docker-buildx
```


## Installation
### 1. Activer Docker

```bash
sudo systemctl enable --now docker.socket
sudo usermod -aG docker $USER   # nécessite un redémarrage de session
```

### 2. Cloner le dépôt

```bash
git clone https://github.com/Dudukun1871/ocr-projet05-mongodb_migration.git
cd ocr-projet05-mongodb_migration
```

### 3. Configurer les variables d'environnement

```bash
cp .sample_env .env
```

Puis compléter le .env :
    - MONGODB_INITDB_ROOT_USERNAME : nom de l'administrateur
    - MONGODB_INITDB_ROOT_PASSWORD : mot de passe de l'administrateur
    - MONGODB_HOST, MONGODB_PORT : hôte et port de connexion
    - MONGODB_DB, MONGODB_TEST_DB, COLLECTION_NAME : nommage

### 4. Construire et lancer

```bash
docker buildx build --network host --tag migrator-image .
docker-compose up
```

### 5. Vérifier les logs

```bash
docker logs migrator
docker logs mongodb
```

## Fonctionnement du programme

Le point d'entrée main.py instancie un Migrator et lance la migration.
    - config/settings.py — charge les paramètres depuis le .env (URI, nom de la base, nom de la collection, chemins des fichiers).
    - src/migration/csv_reader.py — lit le CSV, convertit les types selon expected_types.json, supprime les doublons, normalise les montants de facturation (les montants négatifs et les valeurs manquantes deviennent 0), ajoute un champ Name_search pour la recherche insensible à la casse, et valide les préconditions.
    - src/database/connection.py — gère la connexion à MongoDB via un context manager (ouverture/fermeture automatiques).
    - src/database/setup_indexes.py — crée les index de la collection.
    - src/migration/migrator.py — orchestre la migration : validation, création des index, puis insertion en masse (insert_many).

## Système d'authentification et rôles

En plus du compte root (défini via le .env), deux rôles personnalisés restreints à la base medical_data sont prévus :
    - readOnlyCustom : lecture seule (find)
    - readWriteCustom : lecture et écriture (find, insert, update, remove)

Exemple de création d'un rôle en lecture seule (via mongosh) :
```mongosh
use medical_data
db.createRole({
  role: "readOnlyCustom",
  privileges: [
    { resource: { db: "medical_data", collection: "" }, actions: ["find"] }
  ],
  roles: [ { role: "read", db: "medical_data" } ]
});
```

Exemple de création d'un utilisateur :
```mongosh
db.createUser({
  user: "user",
  pwd: "pass",
  roles: [ { role: "readOnlyCustom", db: "medical_data" } ]
})
```

## Tests

Le projet inclut trois suites de tests (dossier src/tests) :
    - test_preconditions.py — le CSV existe, n'est pas vide, ne contient pas de doublons, et les montants de facturation sont valides.
    - test_connection.py — la connexion à MongoDB est établie correctement.
    - test_data_integrity.py — après migration : le nombre de documents correspond au CSV, toutes les colonnes sont présentes, et les types de données sont corrects. Une base de test dédiée (MONGODB_TEST_DB) est utilisée puis supprimée.

Lancer les tests :
```bash
python -m unittest discover -s src/tests
```

## Technologies

Python, MongoDB, PyMongo, Pandas, Docker, Docker Compose.
