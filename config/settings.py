import os
from dotenv import load_dotenv

# Charge les variables d'environnement
load_dotenv('./.env')

class Settings:
    """
    Classe centralisant la configuration du projet.
    """

    @classmethod
    def get_mongodb_uri(cls):
        """
        Lève une erreur si une variable d'environnement est manquante.
        Retourne l'URI de connexion à MongoDB.
        """
        required_vars = [
            'MONGODB_INITDB_ROOT_USERNAME',
            'MONGODB_INITDB_ROOT_PASSWORD',
            'MONGODB_HOST',
            'MONGODB_PORT',
            'MONGODB_DB'
        ]
        for var in required_vars:
            if not os.getenv(var):
                raise ValueError(f"Variable d'environnement manquante : {var}")
        return (
            f"mongodb://{os.getenv('MONGODB_INITDB_ROOT_USERNAME')}:"
            f"{os.getenv('MONGODB_INITDB_ROOT_PASSWORD')}@"
            f"{os.getenv('MONGODB_HOST')}:{os.getenv('MONGODB_PORT')}/"
        )

    @classmethod
    def get_mongodb_db(cls):
        """
        Retourne le nom de la base de données MongoDB.
        """
        return os.getenv('MONGODB_DB')

    @classmethod
    def get_collection_name(cls):
        """
        Retourne le nom de la collection MongoDB.
        """
        return os.getenv('COLLECTION_NAME')

    @classmethod
    def get_csv_path(cls):
        """
        Retourne le chemin du fichier CSV.
        """
        return './data/healthcare_dataset.csv'

    @classmethod
    def get_expected_types_path(cls):
        """
        Retourne le chemin du fichier JSON des types attendus.
        """
        return './data/expected_types.json'