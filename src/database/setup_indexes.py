from pymongo.errors import OperationFailure
from src.database.connection import MongoDBConnection
from config.settings import Settings

class IndexManager:
    """
    Classe responsable de la création et de la gestion des index pour la collection cible.
    """

    def __init__(self, db_name=None):
        self.db_name = db_name

    def ensure_indexes(self, collection):
        """
        Crée les index recommandés pour les requêtes typiques.
        """
        collection.create_index([("Name_search", 1)], name="id_name_search")
        collection.create_index([("Hospital", 1)], name="id_hospital_date")
        collection.create_index([("Doctor", 1)], name="id_doctor")
        collection.create_index([("Insurance Provider", 1)], name="id_insurance")

    def run(self):
        """
        Ouvre une connexion et applique les index sur la collection cible.
        """
        with MongoDBConnection() as db:
            collection = db.get_collection(self.db_name)
            self.ensure_indexes(collection)
