import sys

MAPPINGS = {
    "app/orders.py": "tests/test_orders.py",
    "app/inventory.py": "tests/test_inventory.py",
}

targets = []
for arg in sys.argv[1:]:
    clean = arg.replace("\\", "/").lstrip("./")
    test_file = MAPPINGS.get(clean)
    if test_file and test_file not in targets:
        targets.append(test_file)

if targets:
    print(f"python -m pytest {' '.join(targets)} -v")
else:
    print("python -m pytest tests -v")