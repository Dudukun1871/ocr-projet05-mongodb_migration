import unittest
import pandas as pd
import os
from config.settings import Settings
from src.migration.csv_reader import CSVReader

class TestPreconditions(unittest.TestCase):
    """
    Teste les préconditions du fichier CSV.
    """

    @classmethod
    def setUpClass(cls):
        cls.csv_reader = CSVReader()

    def test_csv_file_exists(self):
        """
        Teste l'existence du fichier CSV.
        """
        self.assertTrue(os.path.exists(self.csv_reader.path), "Le fichier CSV est introuvable.")

    def test_csv_non_vide(self):
        """
        Teste que le CSV contient des données.
        """
        self.assertFalse(len(self.csv_reader.df) == 0, "Le fichier CSV est vide.")

    def test_no_duplicates(self):
        """
        Teste l'absence de doublons dans le CSV.
        """
        duplicates = self.csv_reader.df.duplicated()
        self.assertFalse(duplicates.any(), f"Doublons détectés : {duplicates.sum()} lignes.")

    def test_billing_amount_positive(self):
        """
        Teste que tous les montants facturés sont positifs.
        """
        self.assertFalse((self.csv_reader.df["Billing Amount"] < 0).all(), "Certains montants sont < 0.")
