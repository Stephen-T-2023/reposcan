# RepoScan

A lightweight CLI tool to analyze code repositories and generate a **Project Health Report**.  
Designed for developers to quickly see repository size, language composition, dependencies, TODOs, tests, CI configuration, and potential secrets.

---

## Features

- Recursive scan of any folder
- Counts:
  - Total files
  - Total size (B / KB / MB / GB)
  - Language breakdown (grouping insignificant languages into **Other**)
  - TODO / FIXME comments
  - Tests and CI config presence
  - Dependencies (Node.js + Python)
  - Potential secrets detection (`.env` files, common API keys, tokens, passwords)
- Ignores common noise directories (`.git`, `node_modules`, `venv`, etc.)
- Fully portable: run anywhere without per-project setup

---

### Optional Setup For Global Use


1. Pick a central location for this script
    - e.g C:\Tools\reposcan.py
2. Add folder to your system PATH
    - Right click This PC -> Properties -> Advanced system settings -> Environment variables
    - Under system variables find Path -> Edit -> New
    - Add the folder path e.g C:\Tools
    - Ok and Save
3. Create reposcan.bat in same folder

@echo off
python C:\Tools\reposcan.py %*

4. Run command in a different project folder
    - reposcan .