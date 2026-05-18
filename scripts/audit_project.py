from pathlib import Path 
import re

# On stocke des variables globales contenant les chemins des différents répertoires.
BASE_DIR = Path(__file__).resolve().parent.parent
WEB_DIR = BASE_DIR / "web"
DATA_DIR = BASE_DIR / "data"
AUDIT_PATH = BASE_DIR / "audit.md" # Le fichier "audit.md" est généré automatiquement par ce script.

# On crée une liste des fichiers HTML attendus dans le répertoire Web.
REQUIRED_HTML_FILES = [
    "index.html",
    "methodologie.html",
    "tickets.html",
    "report.html",
]

# On crée une liste des fichiers de données attendus dans le répertoire Data.
REQUIRED_DATA_FILES = [
    "tickets.csv",
    "report.json",
]

# On définit la fonction qui vérifie que les fichiers attendus sont bien présents dans les dossiers correspondants.
def check_required_files():
    issues_files = []
    # On vérifie le contenu du dossier Web.
    for filename in REQUIRED_HTML_FILES:
        path = WEB_DIR / filename
        # Si un fichier est manquant, il est ajouté à la liste de problèmes de fichiers.
        if not path.exists():
            issues_files.append(f"Fichier HTML manquant : web/{filename}")
    # On vérifie le contenu du dossier Data.
    for filename in REQUIRED_DATA_FILES:
        path = DATA_DIR / filename
        # Si un fichier est manquant, il est ajouté à la liste de problèmes de fichiers.
        if not path.exists():
            issues_files.append(f"Fichier data manquant : data/{filename}")
    # La fonction retourne la liste des problèmes de fichiers manquants recensés.
    return issues_files 

# On définit une fonction qui parcourt les fichiers HTML et vérifie les liens internes pour s'assurer qu'ils pointent vers la bonne destination.
def check_internal_links():
    issues_links = []

    # La boucle parcourt le dossier Web
    for filename in REQUIRED_HTML_FILES:
        path = WEB_DIR / filename

        if not path.exists():
            continue  # Si le fichier est manquant, on l'a déjà signalé dans check_required_files()
        # et ouvre et lit chaque fichier rencontré.
        with open(path, "r", encoding="utf-8") as f:
            content = f.read()

            # Vérification des liens internes (ex: href="methodologie.html")
            for target in REQUIRED_HTML_FILES:
                if target in content:
                    target_path = WEB_DIR / target
                    # Si le lien ne pointe pas vers une destination existante ou une destination erronée, on ajoute une entrée à la liste des liens internes cassés.
                    if not target_path.exists():
                        issues_links.append(f"Lien cassé dans {filename} : {target} n'existe pas")
    # La fonction retourne la liste des liens cassés.
    return issues_links

# On définit une fonction pour vérifier l'intégrité du fichier tickets.csv en s'assurant qu'il contient les colonnes attendues et que les données sont correctement formatées.
def check_tickets_csv():
    issues_csv = []
    csv_path = DATA_DIR / "tickets.csv"
    # On stocke les valeurs attendues pour les différentes colonnes du fichier CSV.
    expected_priority_values = {"Basse", "Moyenne", "Haute", "Critique"}
    expected_status_values = {"Ouvert", "En cours", "Fermé"}
    expected_assignee_values = {"Front", "DSI", "Sécurité", "Data", "Infra"}
    expected_category_values = {"Web", "Sécurité", "JavaScript", "CSS", "Data", "Python", "Documentation"}

    if not csv_path.exists():
        return issues_csv  # Le fichier manquant est déjà signalé dans check_required_files()

    # On ouvre le fichier CSV
    with open(csv_path, "r", encoding="utf-8") as f:
        header = f.readline().strip().split(",")
        expected_columns = ["id", "title", "priority", "status", "assignee", "category"]
        # On compare la première ligne avec la liste des colonnes attendues définie au-dessus. Si elles ne correspondent pas, on ajoute une entrée à la liste des erreurs.
        if header != expected_columns:
            issues_csv.append(f"Colonnes incorrectes dans tickets.csv : attendu {expected_columns}, trouvé {header}")

        # Vérification des données (ex: id doit être un entier)
        for line_num, line in enumerate(f, start=2):
            parts = line.strip().split(",")
        
            if len(parts) != len(expected_columns):
                issues_csv.append(f"Ligne {line_num} dans tickets.csv a un nombre de colonnes incorrect")
                continue

            id_str, title, priority, status, assignee, category = parts
            if not re.search(r"^[A-Z]+-\d{3}$", id_str):
                issues_csv.append(f"Ligne {line_num} dans tickets.csv : id doit être un entier")# A améliorer ! Id est composé de capitales, d'un tiret et de 3 entiers.

            if priority not in expected_priority_values:
                issues_csv.append(f"Ligne {line_num} dans tickets.csv : priority doit être l'une de {expected_priority_values}")

            if status not in expected_status_values:
                issues_csv.append(f"Ligne {line_num} dans tickets.csv : status doit être l'une de {expected_status_values}")

            if assignee not in expected_assignee_values:
                issues_csv.append(f"Ligne {line_num} dans tickets.csv : assignee doit être l'une de {expected_assignee_values}")

            if category not in expected_category_values:
                issues_csv.append(f"Ligne {line_num} dans tickets.csv : category doit être l'une de {expected_category_values}")

    return issues_csv

# On définit une fonction pour vérifier que le fichier report.json est bien formé et contient les champs attendus.
def check_report_json():
    import json

    issues_json = []
    json_path = DATA_DIR / "report.json"

    if not json_path.exists():
        return issues_json  # Le fichier manquant est déjà signalé dans check_required_files()

    try:
        with open(json_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            #print(data)

            expected_fields = ["zone", "risk", "needs", "infected", "priority", "status", "drone_access", "summary", "last_update"]
            for i in range(len(data)):
                for field in expected_fields:
                    if field not in data[i]:
                        issues_json.append(f"Champ manquant dans report.json : {field}")

    except json.JSONDecodeError as e:
        issues_json.append(f"report.json n'est pas un JSON valide : {e}")

    return issues_json

# On définit une fonction pour vérifier que les fichiers HTML ne contiennent pas de contenus sensibles ou d'informations qui ne devraient pas être exposées.
def check_sensitive_content():
    issues_sensitive = []
    sensitive_keywords = ["password", "secret", "key", "token", "credentials"]

    for html_file in WEB_DIR.glob("*.html"):
        with open(html_file, "r", encoding="utf-8") as f:
            content = f.read()
            content_lower = content.lower()  # On convertit le contenu en minuscules pour une recherche insensible à la casse.
            for keyword in sensitive_keywords:
                
                if keyword in content_lower:
                    issues_sensitive.append(f"Mot-clé sensible '{keyword}' trouvé dans {html_file}")

    return issues_sensitive

# On définit une fonction pour écrire le rapport d'audit dans un fichier Markdown.
def write_audit_report(results):
    with open(AUDIT_PATH, "w", encoding="utf-8") as f:
        f.write("# Rapport d'audit\n\n")
        for category, issues in results.items():
            f.write(f"## {category}\n\n")
            for issue in issues:
                f.write(f"- {issue}\n")
            f.write("\n")

# Fonction principale.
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