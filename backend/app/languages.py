from enum import Enum


class Language(str, Enum):
    python = "Python"
    java = "Java"
    cpp = "C++"
    rust = "Rust"


# judge0_id values are for Judge0 CE; we confirm them against your server in Step 4.
RUNTIMES = {
    Language.python: {"judge0_id": 71, "time_multiplier": 3},
    Language.java: {"judge0_id": 62, "time_multiplier": 2},
    Language.cpp: {"judge0_id": 54, "time_multiplier": 1},
    Language.rust: {"judge0_id": 73, "time_multiplier": 1},
}
