import platform

SYSTEM = platform.system()

if SYSTEM == "Linux":
    TARGET = "linux"

elif SYSTEM == "Windows":
    TARGET = "windows"

else:
    raise RuntimeError(f"Unsupported platform: {SYSTEM}")

IS_LINUX = TARGET == "linux"
IS_WINDOWS = TARGET == "windows"
