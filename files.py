import os

WORKSPACE_ROOT = os.path.abspath("workspace")


def _safe_path(filename):
    os.makedirs(WORKSPACE_ROOT, exist_ok=True)
    path = os.path.abspath(os.path.join(WORKSPACE_ROOT, filename))

    if not path.startswith(WORKSPACE_ROOT):
        raise ValueError("Path outside workspace is not allowed")

    return path


def list_files():
    os.makedirs(WORKSPACE_ROOT, exist_ok=True)
    return {"files": os.listdir(WORKSPACE_ROOT)}


def read_file(filename, start_line=1, read_lines=50):
    path = _safe_path(filename)

    if not os.path.exists(path):
        return {"error": "File not found"}

    with open(path, "r", encoding="utf-8") as f:
        lines = f.readlines()

    start = max(start_line - 1, 0)
    end = min(start + read_lines, len(lines))

    content = [
        f"{i + 1}: {lines[i].rstrip()}"
        for i in range(start, end)
    ]

    return {
        "content": "\n".join(content),
        "start_line": start_line,
        "has_more": end < len(lines)
    }


def write_file(filename, content):
    path = _safe_path(filename)

    with open(path, "w", encoding="utf-8") as f:
        f.write(content)

    return {"status": "written", "filename": filename}


def edit_file(filename, start_line=None, end_line=None, new_text="", mode="replace"):
    path = _safe_path(filename)

    if not os.path.exists(path):
        return {"error": "File not found"}

    with open(path, "r", encoding="utf-8") as f:
        lines = f.readlines()

    old_preview = ""

    if mode == "append":
        lines.append(new_text + "\n")

    elif mode == "delete":
        old_preview = "".join(lines[start_line - 1:end_line])
        del lines[start_line - 1:end_line]

    else:
        old_preview = "".join(lines[start_line - 1:end_line])
        new_lines = [line + "\n" for line in new_text.split("\n")]
        lines[start_line - 1:end_line] = new_lines

    with open(path, "w", encoding="utf-8") as f:
        f.writelines(lines)

    return {
        "status": "edited",
        "mode": mode,
        "diff_preview": {
            "old": old_preview,
            "new": new_text
        }
    }