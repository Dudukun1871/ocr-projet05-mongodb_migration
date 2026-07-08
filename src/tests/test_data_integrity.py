import unittest
import pandas as pd
import json
import os
from datetime import datetime
from config.settings import Settings
from src.database.connection import MongoDBConnection
from src.migration.migrator import Migrator

class TestDataIntegrity(unittest.TestCase):
    """
    Teste l'intégrité des données entre le CSV et MongoDB.
    """

    @classmethod
    def setUpClass(cls):
        cls.db_name = f"{os.getenv('MONGODB_TEST_DB')}"
        cls.migrator = Migrator(cls.db_name)
        cls.migrator.migrate()

        cls.nb_rows = len(cls.migrator.csv_reader.df)
        cls.csv_cols = set(cls.migrator.csv_reader.df.columns)

        # Chargement des types attendus
        with open(Settings.get_expected_types_path(), "r") as f:
            cls.expected_types = json.load(f)

    def test_nb_rows(self):
        """
        Teste que le nombre de documents correspond au nombre de lignes du CSV.
        """
        with MongoDBConnection() as db:
            collection = db.get_collection(self.db_name)
            mongo_count = collection.count_documents({})
            self.assertEqual(mongo_count, self.nb_rows, f"Nombre de documents différent (CSV: {self.nb_rows}, MongoDB: {mongo_count})")

    def test_columns(self):
        """
        Teste que toutes les colonnes du CSV sont présentes dans MongoDB.
        """
        with MongoDBConnection() as db:
            collection = db.get_collection(self.db_name)
            doc_db = collection.find_one()
            db_cols = set(doc_db.keys())
            missing_cols = self.csv_cols - db_cols
            self.assertEqual(len(missing_cols), 0, f"Colonnes manquantes : {missing_cols}")

    def test_data_types(self):
        """
        Teste que les types de données sont corrects.
        """
        with MongoDBConnection() as db:
            collection = db.get_collection(self.db_name)
            for doc in collection.find({}).limit(10):
                for field, expected_type in self.expected_types.items():
                    self.assertIn(field, doc, f"Champ {field} manquant dans un document.")
                    if expected_type == "int":
                        self.assertIsInstance(doc[field], int, f"Le champ {field} n'est pas un entier.")
                    elif expected_type == "float":
                        self.assertIsInstance(doc[field], float, f"Le champ {field} n'est pas un flottant.")
                    elif expected_type == "str":
                        self.assertIsInstance(doc[field], str, f"Le champ {field} n'est pas une chaîne de caractères.")
                    elif expected_type == "date":
                        self.assertIsInstance(doc[field], datetime, f"Le champ {field} n'est pas une date (format datetime).")

    @classmethod
    def tearDownClass(cls):
        """
        Nettoie la collection après les tests.
        """
        with MongoDBConnection() as db:
            collection = db.get_collection(cls.db_name)
            collection.delete_many({})
            db.client.drop_database(cls.db_name)
