"""
Generates compile_commands.json
"""
import json
from forge.compiler import CompileCommand

def save_compile_commands_json(config: dict, compile_commands: list[CompileCommand]):
    """Generates the compile_commands.json file"""
    data = []
    
    for cmd in compile_commands:
        d: dict[str, str] = {
            "directory": str(cmd.directory),
            "command": cmd.command,
            "file": str(cmd.source),
        }
        data.append(d)

    output_file = (config["project"]["root"] / "compile_commands.json")

    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)
