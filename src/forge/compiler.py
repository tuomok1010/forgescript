'''
This scrpt is responsible for building all source files
'''
from forge.types import BuildStats, CompileCommand
from forge.logger import log
from pathlib import Path
import subprocess

def create_compile_cmd(config: dict, source: Path, obj: Path):
    # Add compiler + flags to the compile command
    cmd = [config['compiler']['executable']]
    cmd.extend(config['compiler']['flags'])

    # Add preprocessor defines
    for define in config["compiler"]["defines"]:
        cmd.append(f"-D{define}")

    # Add include directories to the compile command
    for path in config['source']['include_dirs']:
        path = (config["project"]["root"] / path)
        cmd.extend(["-I", str(path)])

    # Add sources and output directories to the command
    cmd.extend(["-c", str(source), "-o", str(obj)])

    return cmd

def compile_source(config: dict, source: Path, stats: BuildStats, compile_commands: list[CompileCommand]):
    # Get source file relative path to root
    rel_src_path = source.relative_to(config["project"]["root"])

    # Create an absolute obj directory path
    obj_dir  = (config["project"]["root"] / config["output"]["obj_dir"])

    # Append relative source file path to obj directory path
    obj_file = (obj_dir / rel_src_path.with_suffix(".o"))

    # Ensure that the directories exist for the obj file
    obj_file.parent.mkdir(parents=True, exist_ok=True)

    # Generate command
    cmd = create_compile_cmd(config, source, obj_file)

    # Save the compile command in the cmds list for later saving into .json
    compile_commands.append(CompileCommand(directory=config["project"]["root"], command=" ".join(cmd), source=source))

    # Check if obj file exist, and skip compile if no changes
    if obj_file.exists():
        source_time = source.stat().st_mtime
        object_time = obj_file.stat().st_mtime

        if object_time >= source_time:
            log.info(f"Skipping {rel_src_path} (up-to-date)")
            stats.skipped += 1
            return

    # Compile!
    try:
        log.info(f"Compiling {rel_src_path}...")
        subprocess.run(cmd, check=True, capture_output=True, text=True)
        stats.compiled += 1
        
    except subprocess.CalledProcessError as e:
        log.error(f"Compilation failed for {rel_src_path}")
        log.error(e.stderr)
        stats.failed += 1
    

def compile_sources(config, sources, stats):
    stats.compiled = 0
    stats.skipped = 0
    stats.failed = 0

    compile_commands: list[CompileCommand] = []
    
    for source in sources:
        compile_source(config, source, stats, compile_commands)

    log.info(f"Compile complete")
    return compile_commands
