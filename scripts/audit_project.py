from pathlib import Path 

BASE_DIR = Path(__file__).resolve().parent.parent
WEB_DIR = BASE_DIR / "web"
DATA_DIR = BASE_DIR / "data"
AUDIT_PATH = BASE_DIR / "audit.md"

REQUIRED_HTML_FILES = [
    "index.html",
    "methodologie.html",
    "tickets.html",
    "report.html",
]

REQUIRED_DATA_FILES = [
    "tickets.csv",
    "report.json",
]

def check_required_files():
    issues_files = []

    for filename in REQUIRED_HTML_FILES:
        path = WEB_DIR / filename

        if not path.exists():
            issues_files.append(f"Fichier HTML manquant : web/{filename}")

    for filename in REQUIRED_DATA_FILES:
        path = DATA_DIR / filename

        if not path.exists():
            issues_files.append(f"Fichier data manquant : data/{filename}")

    return issues_files 

# On définit une fonction qui parcourt les fichiers HTML et vérifie les liens internes pour s'assurer qu'ils pointent vers la bonne destination.
def check_internal_links():
    issues_links = []

        # Parcours des fichiers HTML
    for filename in REQUIRED_HTML_FILES:
        path = WEB_DIR / filename

        if not path.exists():
            continue  # Si le fichier est manquant, on l'a déjà signalé dans check_required_files()

        with open(path, "r", encoding="utf-8") as f:
            content = f.read()

            # Vérification des liens internes (ex: href="methodologie.html")
            for target in REQUIRED_HTML_FILES:
                if target in content:
                    target_path = WEB_DIR / target
                    if not target_path.exists():
                        issues_links.append(f"Lien cassé dans {filename} : {target} n'existe pas")

    return issues_links

# On définit une fonction pour vérifier l'intégrité du fichier tickets.csv en s'assurant qu'il contient les colonnes attendues et que les données sont correctement formatées.
def check_tickets_csv():
    issues_csv = []
    csv_path = DATA_DIR / "tickets.csv"

    if not csv_path.exists():
        continue  # Le fichier manquant est déjà signalé dans check_required_files()

    with open(csv_path, "r", encoding="utf-8") as f:
        header = f.readline().strip().split(",")
        expected_columns = ["id", "title", "priority", "status", "assignee", "category"]

        if header != expected_columns:
            issues_csv.append(f"Colonnes incorrectes dans tickets.csv : attendu {expected_columns}, trouvé {header}")

        # Vérification des données (ex: id doit être un entier)
        for line_num, line in enumerate(f, start=2):
            parts = line.strip().split(",")
            if len(parts) != len(expected_columns):
                issues_csv.append(f"Ligne {line_num} dans tickets.csv a un nombre de colonnes incorrect")
                continue

            id_str, title, priority, status, assignee, category = parts
            if not id_str.isdigit():
                issues_csv.append(f"Ligne {line_num} dans tickets.csv : id doit être un entier")

    return issues_csv

# On définit une fonction pour vérifier que le fichier report.json est bien formé et contient les champs attendus.
def check_report_json():
    import json

    issues_json = []
    json_path = DATA_DIR / "report.json"

    if not json_path.exists():
        continue  # Le fichier manquant est déjà signalé dans check_required_files()

    try:
        with open(json_path, "r", encoding="utf-8") as f:
            data = json.load(f)

            expected_fields = ["zone", "risk", "needs", "infected", "priority", "status", "drone_access", "summary", "details", "recommendations"]
            for field in expected_fields:
                if field not in data:
                    issues_json.append(f"Champ manquant dans report.json : {field}")

    except json.JSONDecodeError as e:
        issues_json.append(f"report.json n'est pas un JSON valide : {e}")

    return issues_json

def main():
    results = {
        "Fichiers requis": check_required_files(),
        "Liens internes": check_internal_links(),
        "CSV tickets": check_tickets_csv(),
        "JSON rapport": check_report_json(),
        "Contenus sensibles": check_sensitive_content(),
    }

    write_audit_report(results)

    print(f"Audit terminé : {AUDIT_PATH}")


if __name__ == "__main__":
    main()