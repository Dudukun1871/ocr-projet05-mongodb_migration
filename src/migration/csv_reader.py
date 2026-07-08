import pandas as pd
import json
import os
from config.settings import Settings

class CSVReader:
    """
    Classe dédiée à la lecture et validation du CSV.
    """

    def __init__(self):
        self.path = Settings.get_csv_path()
        self.df = pd.read_csv(self.path)
        self.expected_types = self._load_expected_types()
        self._convert_types()
        self.drop_duplicates()
        self.normalize_billing()
        self.normalize_names()
    
    def _load_expected_types(self):
        """
        Charge les types attendus depuis expected_types.json.
        """
        with open(Settings.get_expected_types_path(), "r") as f:
            return json.load(f)
   
    def _convert_types(self):
        """
        Convertit les colonnes du DataFrame selon expected_types.json.
        """
        for column, expected_type in self.expected_types.items():
            if column in self.df.columns:
                if expected_type == "int":
                    self.df[column] = pd.to_numeric(self.df[column], errors="coerce").astype("Int64")
                elif expected_type == "float":
                    self.df[column] = pd.to_numeric(self.df[column], errors="coerce").astype(float)
                elif expected_type == "str":
                    self.df[column] = self.df[column].astype(str)
                elif expected_type == "date":
                    self.df[column] = pd.to_datetime(self.df[column], errors="coerce")

    def drop_duplicates(self):
        """
        Supprime les lignes doublon.
        """
        self.df.drop_duplicates(inplace=True)

    def normalize_billing(self):
        """
        Remplace les montants négatifs par 0.
        """
        if "Billing Amount" in self.df.columns:
            self.df["Billing Amount"] = pd.to_numeric(self.df["Billing Amount"], errors="coerce").fillna(0)
            self.df.loc[self.df["Billing Amount"] < 0, "Billing Amount"] = 0
    
    def normalize_names(self):
        """
        Ajoute un champ normalisé pour les recherches insensibles à la casse.
        Construit 'Name_search' en lower-case sans espaces superflus.
        """
        if "Name" in self.df.columns:
            self.df["Name_search"] = self.df["Name"].str.strip()
            self.df["Name_search"] = self.df["Name"].str.title()

    def validate(self):
        """
        Valide les préconditions du CSV.
        """
        if not os.path.exists(self.path):
            raise FileNotFoundError(f"Fichier CSV introuvable : {self.path}")
        if len(self.df) == 0:
            raise ValueError("Le fichier CSV ne contient aucune donnée.")

    def to_records(self):
        """
        Retourne la liste de dicts prête à insérer en MongoDB
        (en remplaçant les valeurs pandas NA/NaT par None).
        """
        return self.df.where(pd.notnull(self.df), None).to_dict("records")
