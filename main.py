from src.engine.loader import load_postal_csv

data = load_postal_csv("data/CPdescarga.txt")
print("Total:", len(data))
if len(data) > 0:
    print("Primero:", data[0])
    print("Último:", data[len(data) - 1])