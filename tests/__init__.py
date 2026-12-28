# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Test package: puts OnSpec's engine on sys.path. OnSpec's folder is $ONSPEC, or "onspec" beside this one."""
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ONSPEC = os.environ.get("ONSPEC") or os.path.join(os.path.dirname(REPO), "onspec")
ENGINE = os.path.join(ONSPEC, "engine")
if not os.path.isdir(os.path.join(ENGINE, "onspec")):
    raise SystemExit(f"OnSpec's engine isn't at {ENGINE}: set ONSPEC to OnSpec's folder")
if ENGINE not in sys.path:
    sys.path.insert(0, ENGINE)

os.environ.setdefault("ONSPEC_DATABASE", "off")     # no test goes online for the profile database


def tool(name):
    """One of tools/, loaded as a module."""
    import importlib.machinery
    import importlib.util
    loader = importlib.machinery.SourceFileLoader(name.replace("-", "_"), os.path.join(REPO, "tools", name))
    module = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
    loader.exec_module(module)
    return module
