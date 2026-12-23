#!/usr/bin/env python3
"""
rubix_sq_script.py
Bootstrap & compatibility loader enabling `import rubix_sq` from the `rubixsq`
package directory, an installed distribution, or a local Rubixsq ZIP archive.
"""

from __future__ import annotations

import importlib
import importlib.abc
import importlib.machinery
import importlib.util
import os
from pathlib import Path
import sys
import types
import zipfile


def _resolve_rubixsq_package() -> types.ModuleType:
    """Locate and import the underlying `rubixsq` package."""
    # 1. Direct import if `rubixsq` is already on sys.path or installed
    try:
        return importlib.import_module("rubixsq")
    except ModuleNotFoundError:
        pass

    # 2. Search upward from this script and current working directory for a `rubixsq/` folder
    search_roots = [Path(__file__).resolve().parent, Path.cwd().resolve()]
    visited = set()
    for base in search_roots:
        for candidate_dir in (base, *base.parents):
            if candidate_dir in visited:
                continue
            visited.add(candidate_dir)
            pkg_init = candidate_dir / "rubixsq" / "__init__.py"
            if pkg_init.is_file():
                parent_str = str(candidate_dir)
                if parent_str not in sys.path:
                    sys.path.insert(0, parent_str)
                return importlib.import_module("rubixsq")

    # 3. Fallback: load directly from Rubixsq_all_documents.zip if present nearby
    zip_names = ("Rubixsq_all_documents.zip", "rubixsq_all_documents.zip")
    for base in search_roots:
        for candidate_dir in (base, *base.parents):
            for zname in zip_names:
                zpath = candidate_dir / zname
                if zpath.is_file():
                    with zipfile.ZipFile(zpath, "r") as zf:
                        if "rubixsq/__init__.py" in zf.namelist():
                            zpath_str = str(zpath)
                            if zpath_str not in sys.path:
                                sys.path.insert(0, zpath_str)
                            return importlib.import_module("rubixsq")

    raise ModuleNotFoundError(
        "Unable to locate the `rubixsq` package directory or `Rubixsq_all_documents.zip`. "
        "Place `rubix_sq_script.py` alongside `rubixsq/` or install `rubixsq`."
    )


class _RubixSqAliasFinder(importlib.abc.MetaPathFinder):
    """Redirects `rubix_sq` and `rubix_sq.<submodule>` imports to `rubixsq`."""

    def find_spec(self, fullname: str, path=None, target=None):
        if fullname != "rubix_sq" and not fullname.startswith("rubix_sq."):
            return None

        target_name = "rubixsq" + fullname[len("rubix_sq"):]
        target_spec = importlib.util.find_spec(target_name)
        if target_spec is None:
            return None

        loader = _RubixSqAliasLoader(target_name)
        is_pkg = target_spec.submodule_search_locations is not None
        spec = importlib.machinery.ModuleSpec(
            name=fullname,
            loader=loader,
            origin=target_spec.origin,
            is_package=is_pkg,
        )
        if is_pkg:
            spec.submodule_search_locations = list(target_spec.submodule_search_locations)
        return spec


class _RubixSqAliasLoader(importlib.abc.Loader):
    """Loads the target `rubixsq` module and binds it under `rubix_sq` in sys.modules."""

    def __init__(self, target_name: str):
        self.target_name = target_name

    def create_module(self, spec):
        return importlib.import_module(self.target_name)

    def exec_module(self, module):
        # Target module has already been executed by importlib.import_module
        pass


def enable_rubix_sq_import() -> types.ModuleType:
    """Register the `rubix_sq` import alias and return the loaded module."""
    base_pkg = _resolve_rubixsq_package()

    if not any(isinstance(finder, _RubixSqAliasFinder) for finder in sys.meta_path):
        sys.meta_path.insert(0, _RubixSqAliasFinder())

    sys.modules["rubix_sq"] = base_pkg
    return importlib.import_module("rubix_sq")


# Automatically enable `import rubix_sq` whenever `rubix_sq_script` is imported
rubix_sq = enable_rubix_sq_import()


if __name__ == "__main__":
    import rubix_sq
    from rubix_sq import RubixCrypt, RubixCubeEngine, fib

    print(f"Loaded `rubix_sq` (version={getattr(rubix_sq, '__version__', 'unknown')})")
    print(f"Source file : {rubix_sq.__file__}")
    print(f"Exports     : {', '.join(getattr(rubix_sq, '__all__', []))}")
    print(f"fib(8)      : {fib(8)}")

    crypt = RubixCrypt(descriptor="RUBIX_SQ_IMPORT_CHECK")
    out = crypt.encrypt_message("RUBIX_SQ_READY", user_secret="BCADBRYQPTRG1234567890AB")
    dec = crypt.decrypt_message(out["ciphertext_hex"])
    assert dec == "RUBIX_SQ_READY"
    print(f"Roundtrip   : {out['ciphertext_hex']} -> {dec}")
