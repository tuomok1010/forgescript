'''
This script is responsible for linking executables/shared libraries and
creating static libraries
'''
from forge.logger import log
from forge.toolchain import is_msvc_style, is_gcc_style
from forge.types import BuildStats
from forge.platform import TARGET
from pathlib import Path
import subprocess


def get_output_file(config: dict) -> Path:
    """Creates a full output path + filename with the correct prefix + extension"""
    output_type: str = config["output"]["type"]
    output_name: str = config["output"]["output_name"]

    if TARGET == "windows":
        # Add correct prefix + extension if needed
        if output_type == "executable":
            output_name = f"{output_name}.exe"
        elif output_type == "shared":
            output_name = f"{output_name}.dll"
        elif output_type == "static":
            output_name = f"{output_name}.lib"

    elif TARGET == "linux":
        # Add correct prefix + extension if needed
        if output_type == "executable":
            pass
        elif output_type == "shared":
            output_name = f"lib{output_name}.so"
        elif output_type == "static":
            output_name = f"lib{output_name}.a"

    # Create final output filepath
    output_file: Path = (config["project"]["root"] / config["output"]["build_dir"] / output_name)
    return output_file

def add_lib(cmd, config, lib):
    if is_msvc_style(config):
        cmd.append(f"{lib}.lib")
    else:
        cmd.extend(["-l", lib])

def add_library_directory(cmd, config, path):
    if is_msvc_style(config):
        cmd.append(f"/LIBPATH:{path}")
    else:
        cmd.extend(["-L", str(path)])

def add_output(cmd, config, output_file):
    if is_msvc_style(config):
        cmd.extend([f"/OUT:{output_file}"])
    else:
        cmd.extend(["-o", str(output_file)])

def link_executable(config: dict, objects: list[Path], stats: BuildStats):
    stats.linked = False

    # Get full output filepath
    output_file: Path = get_output_file(config)
    
    # Add linker (in this case same as the compiler)
    cmd = [config["compiler"]["executable"]]

    # Add object files
    cmd.extend(str(obj) for obj in objects)

    # msvc requires all linker options to follow the /link argument
    if is_msvc_style(config):
        cmd.append("/link")

    # Add library directories
    for lib_dir in config["linker"]["lib_dirs"]:
        project_root = config["project"]["root"]
        lib_path = (project_root / lib_dir)
        add_library_directory(cmd, config, lib_path)

    # Add libraries
    for lib in config["linker"]["libs"]:
        add_lib(cmd, config, lib)

    # Add linker flags
    cmd.extend(config["linker"]["flags"])

    # Add output
    add_output(cmd, config, output_file)

    # Link
    try:
        log.info(f"Linking executable {config['output']['output_name']}")
        subprocess.run(cmd, check=True, capture_output=True, text=True)
        stats.linked = True
        log.info("Linking complete")
        
    except subprocess.CalledProcessError as e:
        log.error("Linking failed")
        log.error(e.stderr)
        stats.linked = False

        
def link_shared_library(config: dict, objects: list[Path], stats: BuildStats):
    stats.linked = False

    # Get full output filepath
    output_file: Path = get_output_file(config)
    
    # Add linker (in this case same as the compiler)
    cmd = [config["compiler"]["executable"]]

    # Add object files
    cmd.extend(str(obj) for obj in objects)

    if is_msvc_style(config):
        # msvc requires all linker options to follow the /link argument
        cmd.append("/link")

        # msvc linker must be told where to generate the import library for the DLL.
        import_lib_path: Path = (config["project"]["root"] / config["output"]["build_dir"] / config["output"]["output_name"])
        cmd.append(f"/IMPLIB:{import_lib_path}.lib")

    # Add library directories
    for lib_dir in config["linker"]["lib_dirs"]:
        project_root = config["project"]["root"]
        lib_path = (project_root / lib_dir)
        add_library_directory(cmd, config, lib_path)

    # Add libraries
    for lib in config["linker"]["libs"]:
        add_lib(cmd, config, lib)

    # Add linker flags
    cmd.extend(config["linker"]["flags"])

    # Add output
    add_output(cmd, config, output_file)

    # Link
    try:
        log.info(f"Linking shared library {config['output']['output_name']}")
        subprocess.run(cmd, check=True, capture_output=True, text=True)
        stats.linked = True
        log.info("Linking complete")
        
    except subprocess.CalledProcessError as e:
        log.error("Linking failed")
        log.error(e.stderr)
        stats.linked = False

        
def create_static_library(config: dict, objects: list[Path], stats: BuildStats):
    stats.linked = False

    # Get full output filepath
    output_file: Path = get_output_file(config)
    
    # Use the archiver command to create a static library
    if config["archiver"]["executable"] == "llvm-lib.exe" or config["archiver"]["executable"] == "llvm-lib":
        cmd = [config["archiver"]["executable"], f"/OUT:{str(output_file)}"]
    else:
        cmd = [config["archiver"]["executable"], "rcs", str(output_file)]

    # Add object files
    cmd.extend(str(obj) for obj in objects)

    # Create a static library
    try:
        log.info(f"Creating a static library {config['output']['output_name']}")
        subprocess.run(cmd, check=True, capture_output=True, text=True)
        stats.linked = True
        log.info("Creation complete")
        
    except subprocess.CalledProcessError as e:
        log.error("Creation failed")
        log.error(e.stderr)
        stats.linked = False

        
def link_objects(config: dict, objects: list[Path], stats: BuildStats):
    output_type: str = config["output"]["type"]

    if output_type == "executable":
        link_executable(config, objects, stats)

    elif output_type == "shared":
        link_shared_library(config, objects, stats)

    elif output_type == "static":
        create_static_library(config, objects, stats)

