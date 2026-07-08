from src.migration.migrator import Migrator

def main():
    migrator = Migrator()
    migrator.migrate()

if __name__ == "__main__":
    main()