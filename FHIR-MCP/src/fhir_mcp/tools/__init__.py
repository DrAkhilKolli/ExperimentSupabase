import importlib
import pkgutil
import inspect
from pathlib import Path


def _snake_to_camel(s):
    # create_organizationaffiliation -> createOrganizationAffiliation
    parts = s.split('_')
    return parts[0] + ''.join(p.capitalize() for p in parts[1:])


def setup(app=None):
    """
    Dynamically discover all CRUD/search functions from operations/ modules and build the MCP tool registry.
    Returns a dict: {tool_name: {"func": function, ...}}
    """
    registry = {}
    operations_pkg = __name__ + ".operations"
    operations_path = Path(__file__).parent / "operations"
    for _, modname, ispkg in pkgutil.iter_modules([str(operations_path)]):
        if ispkg:
            continue
        mod = importlib.import_module(f"{operations_pkg}.{modname}")
        for name, obj in inspect.getmembers(mod, inspect.isfunction):
            # Only register functions that match CRUD/search naming
            if name.startswith(("create_", "read_", "update_", "delete_", "search_")):
                # Tool name: e.g. create_organizationaffiliation -> createOrganizationAffiliation
                tool_name = _snake_to_camel(name)
                registry[tool_name] = {"func": obj, "requires_validation": False, "input_schema": None}
    return registry
