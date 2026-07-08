import unittest
from src.database.connection import MongoDBConnection
from config.settings import Settings

class TestMongoDBConnection(unittest.TestCase):
    """
    Teste la connexion à MongoDB.
    """

    def test_connection(self):
        """
        Teste que la connexion retourne un client MongoDB valide.
        """
        with MongoDBConnection() as db:
            info = db.client.server_info()
            self.assertIn("version", info, 
            "La connexion ne retourne pas de client MongoDB valide - la réponse de MongoDB ne contient pas de champ 'version'.")
