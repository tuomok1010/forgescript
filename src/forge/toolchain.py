MSVC_COMPILERS = (
    "clang-cl",
)

GCC_COMPILERS = (
    "gcc",
    "g++",
    "clang",
    "clang++",
)

def is_msvc_style(config: dict) -> bool:
    return (config["compiler"]["executable"] in MSVC_COMPILERS)

def is_gcc_style(config: dict) -> bool:
    return (config["compiler"]["executable"] in GCC_COMPILERS)
