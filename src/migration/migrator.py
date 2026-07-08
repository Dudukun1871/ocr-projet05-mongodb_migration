import csv
from config.settings import Settings
from src.database.connection import MongoDBConnection
from src.migration.csv_reader import CSVReader
from src.database.setup_indexes import IndexManager

class Migrator:
    """
    Classe dédiée à la migration des données du CSV vers MongoDB.
    """

    def __init__(self, db_name=None):
        self.db_name = db_name
        self.csv_reader = CSVReader()

    def migrate(self):
        """
        Exécute la migration.
        """
        self.csv_reader.validate()
        records = self.csv_reader.to_records()
        with MongoDBConnection() as db:
            collection = db.get_collection(self.db_name)
            IndexManager(self.db_name).run()
            result = collection.insert_many(records, ordered=False)
            print(f"{len(records)} documents insérés dans la collection {collection.name}.")
