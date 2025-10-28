"""
Automatic FHIR R4B Tool Generator
Generates CRUD+Search operations for all FHIR resources defined in schemas.

This script automatically creates:
- Create, Read, Update, Delete, Search operations for each resource
- Proper tool registration with metadata
- Type-safe operation signatures

Usage:
    python scripts/generate_fhir_tools.py

Output:
    - src/fhir_mcp/tools/generated_operations.py (all CRUD operations)
    - Updates to tools/__init__.py (tool registry)
    - Updates to metadata.py (SUPPORTED_RESOURCES)
"""

import inspect
import importlib
from pathlib import Path
from typing import List, Dict, Any
import sys

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

def extract_resource_name(class_name: str) -> str:
    """
    Extract resource name from input class name.
    CreatePatientInput -> Patient
    SearchMedicationInput -> Medication
    """
    if class_name.startswith("Create"):
        return class_name.replace("Create", "").replace("Input", "")
    elif class_name.startswith("Search"):
        return class_name.replace("Search", "").replace("Input", "")
    elif class_name.startswith("Update"):
        return class_name.replace("Update", "").replace("Input", "")
    return class_name.replace("Input", "")

def discover_resources_from_schemas() -> Dict[str, Dict[str, str]]:
    """
    Discover all FHIR resources from schema files.
    Returns: {
        "Patient": {
            "create": "CreatePatientInput",
            "search": "SearchPatientInput",
            "update": "UpdatePatientInput"
        },
        ...
    }
    """
    resources = {}
    
    # List all schema modules to scan - ORDER MATTERS for duplicate resolution!
    # Process in order so LATER modules override EARLIER ones
    # fhir_schemas is LAST so it wins for duplicates
    schema_modules = [
        "fhir_mcp.schemas.comprehensive_resources",  # Phase 1 comprehensive (lowest priority)
        "fhir_mcp.schemas.complete_resources",  # Phase 1 additional
        "fhir_mcp.schemas.administrative",
        "fhir_mcp.schemas.clinical",
        "fhir_mcp.schemas.documentation",
        "fhir_mcp.schemas.financial",
        "fhir_mcp.schemas.foundation",
        "fhir_mcp.schemas.medication",
        "fhir_mcp.schemas.research",
        "fhir_mcp.schemas.workflow",
        "fhir_mcp.schemas.phase2_financial",
        "fhir_mcp.schemas.phase3_specialized_clinical",
        "fhir_mcp.schemas.phase4_foundation_metadata",
        "fhir_mcp.schemas.phase5_remaining",
        "fhir_mcp.schemas.fhir_schemas",  # Phase 1 core (HIGHEST PRIORITY - processed last)
    ]
    
    # Scan modules in order - later modules override earlier ones
    for module_name in schema_modules:
        try:
            module = importlib.import_module(module_name)
            
            # Get all classes from module
            for name, obj in inspect.getmembers(module, inspect.isclass):
                if name.endswith("Input") and (name.startswith("Create") or name.startswith("Search") or name.startswith("Update")):
                    resource_name = extract_resource_name(name)
                    
                    if resource_name not in resources:
                        resources[resource_name] = {}
                    
                    # When Create is found, set module and collect Search/Update from THIS module only
                    if name.startswith("Create"):
                        resources[resource_name]["create"] = name
                        resources[resource_name]["module"] = module_name
                        
                        # Also look for Search/Update in the same module
                        search_name = f"Search{resource_name}Input"
                        update_name = f"Update{resource_name}Input"
                        
                        if hasattr(module, search_name):
                            resources[resource_name]["search"] = search_name
                        if hasattr(module, update_name):
                            resources[resource_name]["update"] = update_name
                            
        except (ImportError, ModuleNotFoundError) as e:
            print(f"Warning: Could not import {module_name}: {e}")
            continue
    
    return resources

def generate_operation_code(resource_name: str, operation: str, input_class: str, module: str) -> str:
    """Generate code for a single operation."""
    
    templates = {
        "create": f'''
async def create_{resource_name.lower()}(input: {input_class}) -> dict:
    """
    Create a new {resource_name} resource.
    
    Args:
        input: {resource_name} creation parameters
        
    Returns:
        Created {resource_name} resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("{resource_name}", data)
''',
        
        "read": f'''
async def read_{resource_name.lower()}(id: str) -> dict:
    """
    Read {resource_name} resource by ID.
    
    Args:
        id: {resource_name} resource ID
        
    Returns:
        {resource_name} resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"{{resource_name}}/{{id}}")
'''.replace("{resource_name}", resource_name),
        
        "update": f'''
async def update_{resource_name.lower()}(id: str, input: {input_class if operation == "update" else "Create" + resource_name + "Input"}) -> dict:
    """
    Update existing {resource_name} resource.
    
    Args:
        id: {resource_name} resource ID
        input: Updated {resource_name} parameters
        
    Returns:
        Updated {resource_name} resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"{{resource_name}}/{{id}}", data)
'''.replace("{resource_name}", resource_name),
        
        "delete": f'''
async def delete_{resource_name.lower()}(id: str) -> dict:
    """
    Delete {resource_name} resource by ID.
    
    Args:
        id: {resource_name} resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"{{resource_name}}/{{id}}")
'''.replace("{resource_name}", resource_name),
        
        "search": f'''
async def search_{resource_name.lower()}(params: {input_class}) -> dict:
    """
    Search for {resource_name} resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of {resource_name} resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("{resource_name}", params=query_params)
'''
    }
    
    return templates.get(operation, "")

def generate_all_operations_file(resources: Dict[str, Dict[str, str]]) -> str:
    """Generate complete operations file."""
    
    # Collect unique modules
    modules = set()
    for resource_info in resources.values():
        if "module" in resource_info:
            modules.add(resource_info["module"])
    
    # Generate imports
    imports = ['"""', 'Auto-generated FHIR R4B Operations', 
               'Generated by scripts/generate_fhir_tools.py', 
               'DO NOT EDIT MANUALLY - Changes will be overwritten',
               '"""', '', 
               'from typing import Dict, Any', '']
    
    # Add schema imports
    for module in sorted(modules):
        module_short = module.split(".")[-1]
        imports.append(f"from ..schemas.{module_short} import (")
        
        # Get all input classes from this module
        classes_from_module = []
        for resource_name, info in sorted(resources.items()):
            if info.get("module") == module:
                if "create" in info:
                    classes_from_module.append(f"    {info['create']},")
                if "search" in info:
                    classes_from_module.append(f"    {info['search']},")
                if "update" in info:
                    classes_from_module.append(f"    {info['update']},")
        
        imports.extend(sorted(set(classes_from_module)))
        imports.append(")")
        imports.append("")
    
    code = ["\n".join(imports)]
    code.append("\n# =============================================================================")
    code.append("# AUTO-GENERATED OPERATIONS")
    code.append("# =============================================================================\n")
    
    # Generate operations for each resource
    for resource_name in sorted(resources.keys()):
        info = resources[resource_name]
        
        code.append(f"\n# {'=' * 77}")
        code.append(f"# {resource_name.upper()} OPERATIONS")
        code.append(f"# {'=' * 77}\n")
        
        # CREATE
        if "create" in info:
            code.append(generate_operation_code(resource_name, "create", info["create"], info.get("module", "")))
        
        # READ (always generated)
        code.append(generate_operation_code(resource_name, "read", "", info.get("module", "")))
        
        # UPDATE
        if "create" in info:  # Use Create schema for Update if no dedicated Update schema
            code.append(generate_operation_code(resource_name, "update", info.get("update", info["create"]), info.get("module", "")))
        
        # DELETE (always generated)
        code.append(generate_operation_code(resource_name, "delete", "", info.get("module", "")))
        
        # SEARCH
        if "search" in info:
            code.append(generate_operation_code(resource_name, "search", info["search"], info.get("module", "")))
    
    # Add __all__ export
    all_functions = []
    for resource_name in sorted(resources.keys()):
        all_functions.append(f'    "create_{resource_name.lower()}",')
        all_functions.append(f'    "read_{resource_name.lower()}",')
        all_functions.append(f'    "update_{resource_name.lower()}",')
        all_functions.append(f'    "delete_{resource_name.lower()}",')
        if "search" in resources[resource_name]:
            all_functions.append(f'    "search_{resource_name.lower()}",')
    
    code.append("\n\n__all__ = [")
    code.extend(all_functions)
    code.append("]")
    
    return "\n".join(code)

def generate_tool_registry_entries(resources: Dict[str, Dict[str, str]]) -> List[str]:
    """Generate tool registry entries for __init__.py."""
    
    entries = []
    for resource_name in sorted(resources.keys()):
        resource_lower = resource_name.lower()
        
        # CREATE tool
        entries.append(f'''    ToolInfo(
        name="create_{resource_lower}",
        description=f"Create a new {resource_name} resource",
        operation_func=create_{resource_lower},
        input_schema={resources[resource_name].get("create", "dict")},
    ),''')
        
        # READ tool
        entries.append(f'''    ToolInfo(
        name="read_{resource_lower}",
        description=f"Read {resource_name} resource by ID",
        operation_func=read_{resource_lower},
        input_schema=dict,  # Just ID parameter
    ),''')
        
        # UPDATE tool
        entries.append(f'''    ToolInfo(
        name="update_{resource_lower}",
        description=f"Update existing {resource_name} resource",
        operation_func=update_{resource_lower},
        input_schema={resources[resource_name].get("update", resources[resource_name].get("create", "dict"))},
    ),''')
        
        # DELETE tool
        entries.append(f'''    ToolInfo(
        name="delete_{resource_lower}",
        description=f"Delete {resource_name} resource by ID",
        operation_func=delete_{resource_lower},
        input_schema=dict,  # Just ID parameter
    ),''')
        
        # SEARCH tool
        if "search" in resources[resource_name]:
            entries.append(f'''    ToolInfo(
        name="search_{resource_lower}",
        description=f"Search for {resource_name} resources",
        operation_func=search_{resource_lower},
        input_schema={resources[resource_name]["search"]},
    ),''')
    
    return entries

def main():
    """Main generator function."""
    print("🔍 Discovering FHIR resources from schemas...")
    resources = discover_resources_from_schemas()
    
    print(f"\n✅ Found {len(resources)} FHIR resources")
    for resource in sorted(resources.keys()):
        ops = []
        if "create" in resources[resource]:
            ops.append("CREATE")
        if "search" in resources[resource]:
            ops.append("SEARCH")
        ops.extend(["READ", "UPDATE", "DELETE"])  # Always available
        print(f"   - {resource}: {', '.join(ops)}")
    
    # Calculate total operations
    total_ops = 0
    for resource in resources.values():
        total_ops += 3  # READ, UPDATE, DELETE always present
        if "create" in resource:
            total_ops += 1
        if "search" in resource:
            total_ops += 1
    
    print(f"\n📊 Generating {total_ops} operations for {len(resources)} resources...")
    
    # Generate operations file
    operations_code = generate_all_operations_file(resources)
    
    # Write to file
    output_path = Path(__file__).parent.parent / "src" / "fhir_mcp" / "tools" / "generated_operations.py"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_path, "w") as f:
        f.write(operations_code)
    
    print(f"✅ Generated {output_path}")
    print(f"   {len(operations_code.splitlines())} lines of code")
    
    # Generate tool registry preview
    print("\n📝 Tool registry entries (sample):")
    registry_entries = generate_tool_registry_entries(resources)
    for entry in registry_entries[:5]:  # Show first 5
        print(entry)
    print(f"   ... and {len(registry_entries) - 5} more")
    
    # Generate SUPPORTED_RESOURCES list
    print("\n📋 SUPPORTED_RESOURCES for metadata.py:")
    supported = sorted(resources.keys())
    print(f"SUPPORTED_RESOURCES = {supported}")
    
    print(f"\n🎉 Code generation complete!")
    print(f"   Resources: {len(resources)}")
    print(f"   Operations: {total_ops}")
    print(f"   Next steps:")
    print(f"   1. Review generated_operations.py")
    print(f"   2. Import operations in tools/__init__.py")
    print(f"   3. Register tools in build_tool_registry()")
    print(f"   4. Update metadata.py SUPPORTED_RESOURCES")

if __name__ == "__main__":
    main()
