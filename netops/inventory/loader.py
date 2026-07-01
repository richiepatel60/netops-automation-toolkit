import yaml


def load_inventory(file_path="inventory.yaml"):
    with open(file_path, "r") as file:
        return yaml.safe_load(file)