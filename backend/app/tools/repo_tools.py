import os

def list_repo_structure(repo_path: str):
    """
    Returns a tree-like string of the repository structure.
    """
    structure = []
    for root, dirs, files in os.walk(repo_path):
        # Skip hidden folders like .git
        dirs[:] = [d for d in dirs if not d.startswith('.')]
        level = root.replace(repo_path, '').count(os.sep)
        indent = ' ' * 4 * level
        structure.append(f"{indent}{os.path.basename(root)}/")
        subindent = ' ' * 4 * (level + 1)
        for f in files:
            structure.append(f"{subindent}{f}")
    return "\n".join(structure)

def read_file_content(repo_path: str, relative_path: str):
    """
    Reads the content of a specific file in the repository.
    """
    full_path = os.path.join(repo_path, relative_path)
    if not os.path.exists(full_path):
        return f"Error: File {relative_path} not found."
    try:
        with open(full_path, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        return f"Error reading file: {str(e)}"
