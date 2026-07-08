from pymongo import MongoClient
from pymongo.errors import ConnectionFailure
from config.settings import Settings

class MongoDBConnection:
    """
    Classe gérant la connexion à MongoDB.
    """

    def __enter__(self):
        """
        Établit la connexion à MongoDB.
        Lève une erreur si la tentative de connexion échoue.
        """
        self.client = MongoClient(Settings.get_mongodb_uri())
        try:
            self.client.server_info()
        except ConnectionFailure as e:
            raise ConnectionError(f"Échec de connexion à MongoDB : {e}")
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """
        Ferme la connexion à MongoDB.
        """
        self.client.close()

    def get_collection(self, db_name=None):
        """
        Retourne une collection MongoDB.
        """
        db = self.client[db_name or Settings.get_mongodb_db()]
        return db[Settings.get_collection_name()]
