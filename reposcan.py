import sys
from pathlib import Path

#Dictionary for file extensions to file language names
EXT_TO_LANG = {
    ".py": "Python",
    ".js": "JavaScript",
    ".ts": "TypeScript",
    ".java": "Java",
    ".c": "C",
    ".cpp": "C++",
    ".cs": "C#",
    ".go": "Go",
    ".html": "HTML",
    ".css": "CSS",
    ".json": "JSON",
    ".md": "Markdown",
    "": "No Ext"
}

IGNORE_DIRS = {".git", "node_modules", "venv", "__pycache__"}

LANG_THRESHOLD = 2 #Percent

SECRET_KEYWORDS = {
    "API_KEY",
    "SECRET",
    "PASSWORD",
    "TOKEN",
    "PRIVATE_KEY",
}

def main():
    #Check if a path argument was provided
    if len(sys.argv) < 2:
        print("Usage: python reposcan.py <path>")
        sys.exit(1)
    
    #Get the path argument
    path_str = sys.argv[1]
    path = Path(path_str)

    #Check that the path exists
    if not path.exists():
        print(f"Error: path '{path}' does not exist")
        sys.exit(1)

    #Check that it is a directory
    if not path.is_dir():
        print(f"Error: path '{path}' is not a directory")
        sys.exit(1)

    #All checks pass, continue
    print(f"Scanning: {path.resolve()}")

    file_count = 0
    language_file_count = 0
    total_size = 0
    language_counts = {}
    todo_count = 0
    has_tests = False
    has_ci = False
    dependencies = 0
    dependency_files = []
    secrets_found = 0
    secret_files = set()

    for item in path.rglob("*"):
        if item.is_file():
            file_count += 1
            total_size += item.stat().st_size

            if not is_in_ignored_folder(item):
                ext = item.suffix.lower()
                language_counts[ext] = language_counts.get(ext, 0) + 1
                language_file_count += 1

            try:
                with open(item, "r", encoding="utf-8") as f:
                    contents = f.read()
                    todo_count += contents.count("TODO")
                    todo_count += contents.count("FIXME")
                    upper_contents = contents.upper()
                    for keyword in SECRET_KEYWORDS:
                        if keyword in upper_contents:
                            secrets_found += upper_contents.count(keyword)
                            secret_files.add(item.name)
            except Exception:
                # skip unreadable/binary files
                pass

            name = item.name.lower()

            if name == ".env" or name.startswith(".env."):
                secret_files.add(item.name)
                secrets_found += 1

            #Node.js
            if name == "package.json":
                try:
                    import json
                    with open(item, "r", encoding="utf-8") as f:
                        data = json.load(f)
                        deps = data.get("dependencies", {})
                        dev_deps = data.get("devDependencies", {})
                        dependencies += len(deps) + len(dev_deps)
                        dependency_files.append("Node (package.json)")
                except Exception:
                    pass
            
            #Python - requirements.txt
            elif name == "requirements.txt":
                try:
                    with open(item, "r", encoding="utf-8", errors="ignore") as f:
                        lines = [
                            line for line in f.readlines()
                            if line.strip() and not line.strip().startswith("#")
                        ]
                        dependencies += len(lines)
                        dependency_files.append("Python (requirements.txt)")
                except Exception:
                    pass
            
            #Python - pipfile
            elif name == "pipfile":
                dependency_files.append("Python (Pipfile)")
            
            #Python - pyproject.toml
            elif name == "pyproject.toml":
                dependency_files.append("Python (pyproject.toml)")

        if item.is_dir() and item.name.lower() in {"test", "tests"}:
            has_tests = True
        if item.is_file():
            if item.name.lower() in {".gitlab-ci.yml"} or str(item).lower().startswith(".github/workflows"):
                has_ci = True
    
    #Sort languages by count descending
    sorted_langs = sorted(language_counts.items(), key=lambda x: x[1], reverse=True)

    # Group small percentages into "Other"
    main_langs = []
    other_count = 0
    for ext, count in sorted_langs:
        percent = (count / language_file_count) * 100
        if percent < LANG_THRESHOLD:
            other_count += count
        else:
            main_langs.append((ext, count))

    if other_count > 0:
        main_langs.append(("Other", other_count))

    print("Project Health Report")
    print("─────────────────────")

    print_field("Files scanned:", file_count)
    print_field("Repo size:", format_size(total_size))

    # Languages (combine into single line)
    lang_list = []
    for ext, count in main_langs:
        lang_name = EXT_TO_LANG.get(ext, ext.upper().lstrip('.'))
        percent = (count / language_file_count) * 100
        lang_list.append(f"{lang_name} ({percent:.0f}%)")
    print_field("Primary languages:", ", ".join(lang_list) if lang_list else "None")

    # Dependencies
    if dependency_files:
        print_field("Dependencies:", f"{dependencies} total")
    else:
        print_field("Dependencies:", "None detected")

    print_field("TODO / FIXME:", todo_count)
    print_field("Test presence:", "Yes" if has_tests else "No")
    print_field("CI config:", "Yes" if has_ci else "No")

    # Secrets
    if secrets_found > 0:
        print_field("Secrets detected:", f"{secrets_found} potential")
    else:
        print_field("Secrets detected:", "None")

def format_size(size_bytes):
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024 ** 2:
        return f"{size_bytes / 1024:.1f} KB"
    elif size_bytes < 1024 ** 3:
        return f"{size_bytes / (1024**2):.1f} MB"
    else:
        return f"{size_bytes / (1024**3):.1f} GB"
    
def is_in_ignored_folder(path):
    return any(part in IGNORE_DIRS for part in path.parts)

def print_field(name, value, width=20):
    print(f"{name.ljust(width)}{value}")

if __name__ == "__main__":
    main()