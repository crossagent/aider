import os
import sys
from pathlib import Path

from aider.repomap import RepoMap


class SimpleIO:
    def read_text(self, filename):
        with open(filename, 'r', encoding='utf-8', errors='replace') as f:
            return f.read()

    def tool_output(self, *messages):
        pass

    def tool_warning(self, *messages):
        print(f"WARNING: {' '.join(str(m) for m in messages)}", file=sys.stderr)

    def tool_error(self, *messages):
        print(f"ERROR: {' '.join(str(m) for m in messages)}", file=sys.stderr)

class SimpleModel:
    def token_count(self, text):
        # Rough approximation: 4 chars per token
        return len(text) // 4

def get_repo_map(chat_files, other_files, root=None, verbose=False):
    """
    Generate a repository map for the given files.
    """
    if root is None:
        root = os.getcwd()

    io = SimpleIO()
    main_model = SimpleModel()

    repo_map = RepoMap(
        map_tokens=1024,
        root=root,
        main_model=main_model,
        io=io,
        verbose=verbose
    )

    return repo_map.get_repo_map(chat_files, other_files)

def find_src_files(directory):
    if not os.path.isdir(directory):
        return [directory]

    src_files = []
    for root, dirs, files in os.walk(directory):
        for file in files:
            src_files.append(os.path.join(root, file))
    return src_files

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python -m aider.get_repo_map <path_to_repo_or_files>")
        sys.exit(1)

    targets = sys.argv[1:]

    chat_fnames = []
    other_fnames = []

    # Simple logic: if a file is explicitly passed, treat it as a 'chat' file (focused)
    # If a directory is passed, scan it for 'other' files.

    # Actually, mimicking the main execution:
    # Usually you want a map OF the repo, perhaps focused on some files.
    # If the user just runs this on a repo, they probably want the whole map.
    # RepoMap usually puts everything in 'other_files' if no chat files are present,
    # but `get_repo_map` returns early if `chat_files` is empty AND `max_context_window` logic ...
    # Wait, in `RepoMap.get_repo_map`:
    # if not other_files: return

    # If I pass everything as `other_files`, it should work.

    for fname in targets:
        if os.path.isdir(fname):
            other_fnames += find_src_files(fname)
        else:
            other_fnames.append(fname)

    # Remove duplicates and resolve paths
    other_fnames = sorted(list(set(os.path.abspath(f) for f in other_fnames)))

    # Run
    result = get_repo_map([], other_fnames)
    if result:
        print(result)
    else:
        print("No repository map generated.")
