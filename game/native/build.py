"""Build the native game with python -m game.native.build build_ext --inplace."""

from pathlib import Path
import unicodedata

from Cython.Build import cythonize
import numpy as np
from setuptools import Extension, setup

import game.constants as Constants
from game.state import GameState


SOURCE = Path("game/native")
CYTHON_DIRECTIVES = {"language_level": 3, "infer_types": True, "annotation_typing": False,
                     "boundscheck": True, "wraparound": True}


def c_array(kind, name, values):
    values = np.asarray(values)
    shape = "".join(f"[{n}]" for n in values.shape)
    text = str(values.astype(int).tolist()).replace("[", "{").replace("]", "}")
    return f"static const {kind} {name}{shape} = {text};"


def tables_header():
    """Constants, GameState offsets and move-space segments for game/native/game.h."""
    lines = [f"#define {name} {getattr(Constants, name)}" for name in
             ("NODES", "EDGES", "CARDS", "TURNS", "NO_UNIT", "GAME_VECTOR_LENGTH", "MOVE_VECTOR_LENGTH",
              "BRITISH_WIN", "MYSORE_WIN", "BRITISH_ARMY", "MYSORE_CARD", "BRITISH_CARD")]
    lines.append(f"#define COASTS {len(Constants.COASTAL_INDICES)}")
    for name in ("EDGE_SOURCES", "EDGE_DESTS", "COASTAL_INDICES", "CARD_VALUE"):
        lines.append(c_array("long", name, getattr(Constants, name)))
    for name in ("KEYS", "COASTAL", "ADJACENCY_MATRIX"):
        lines.append(c_array("bool", name, getattr(Constants, name)))
    for name, value in vars(GameState).items():
        if isinstance(value, slice):
            lines.append(f"#define {name}_SIZE {value.stop - value.start}")
        elif name.startswith("IDX_"):
            lines.append(f"#define {name} {value}")
    offset = 0
    for name, size, _ in Constants.MOVE_SPACE:
        segment = name.upper().replace(" ", "_")
        lines += [f"#define {segment} {offset}", f"#define {segment}_SIZE {size}"]
        offset += size
    for index, name in Constants.INDEX_MAP.items():
        ascii_name = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().upper()
        lines.append(f"#define NODE_{ascii_name} {index}")
    return "\n".join(lines) + "\n"


def game_extension():
    header = Path("build/native/game/tables.h")
    header.parent.mkdir(parents=True, exist_ok=True)
    tables = tables_header()
    if not header.exists() or header.read_text() != tables:
        header.write_text(tables)

    return Extension(
        "game.native._game",
        [str(SOURCE / "_game.pyx"), *map(str, SOURCE.glob("*.c"))],
        include_dirs=[np.get_include(), str(SOURCE), str(header.parent)],
        depends=[str(SOURCE / "game.h"), str(header)],
        extra_compile_args=["-O3"],
    )


if __name__ == "__main__":
    setup(
        name="tigersday-native-game",
        ext_modules=cythonize(
            [game_extension()],
            compiler_directives=CYTHON_DIRECTIVES,
            build_dir="build/cython",
        ),
    )
