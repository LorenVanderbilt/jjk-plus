"""Helpers shared by the patches (patches/*.py). tools/hackbuild.py runs from this folder, so a patch can just
`from patchlib import ...`. Nothing here writes to the ROM by itself."""
import importlib.util
import os

TOOLS = os.path.dirname(os.path.abspath(__file__))
PATCHES = os.path.join(os.path.dirname(TOOLS), "patches")


def _load(path):
    spec = importlib.util.spec_from_file_location(os.path.basename(path).split(".")[0], path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def load_patch(filename):
    """Another patch's module (e.g. "190_ghost.py"), to use its settings and helpers."""
    return _load(os.path.join(PATCHES, filename))


def load_tool(filename):
    """A module from tools/ (e.g. "export_blocks.py")."""
    return _load(os.path.join(TOOLS, filename))


def jsr(addr):
    """The bytes of jsr addr (absolute long)."""
    return bytes.fromhex("4EB9") + addr.to_bytes(4, "big")


def jmp(addr):
    """The bytes of jmp addr (absolute long)."""
    return bytes.fromhex("4EF9") + addr.to_bytes(4, "big")
