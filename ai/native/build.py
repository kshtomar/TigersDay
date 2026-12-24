"""Build native search and its game dependency with python -m ai.native.build build_ext --inplace."""

from pathlib import Path

from Cython.Build import cythonize
from setuptools import Extension, setup

from game.native.build import CYTHON_DIRECTIVES, SOURCE, game_extension

# ai/mcts.py's imports, rebound to the native game, C math and the C policy normalization
IMPORTS = {
    "from math import log, sqrt": "from cython.cimports.libc.math import log, sqrt",
    "from game.engine import get_legal_moves": "from cython.cimports.game.native._game import get_legal_moves",
    "from game.updater import": "from cython.cimports.game.native._game import",
    "\ndef state_key": "\nfrom ai.native._policy import mask_normalize\n\ndef state_key",
}


if __name__ == "__main__":
    native = Path("build/native/ai/native")
    native.mkdir(parents=True, exist_ok=True)
    # ai/mcts.py compiles as ai.native._mcts so the reference search stays importable
    code = Path("ai/mcts.py").read_text()
    for python, native_import in IMPORTS.items():
        assert code.count(python) == 1, python
        code = code.replace(python, native_import)
    (native / "_mcts.py").write_text(code)
    (native / "_mcts.pxd").write_text(Path("ai/native/_mcts.pxd").read_text())
    game = game_extension()
    extensions = [
        game,
        Extension("ai.native._policy", ["ai/native/_policy.pyx", "ai/native/policy.c"],
                  include_dirs=[*game.include_dirs, "ai/native"], depends=game.depends, extra_compile_args=["-O3"]),
        # no fused multiply-add, so search arithmetic rounds exactly like Python
        Extension("ai.native._mcts", [str(native / "_mcts.py")],
                  include_dirs=game.include_dirs, depends=game.depends, extra_compile_args=["-O3", "-ffp-contract=off"]),
        # rounds like Python too, and keeps its assertions
        Extension("ai.native._search", ["ai/native/_search.pyx", *map(str, SOURCE.glob("*.c"))], language="c++",
                  include_dirs=[*game.include_dirs, "ai/native"], depends=[*game.depends, "ai/native/search.h"],
                  extra_compile_args=["-O3", "-ffp-contract=off"], undef_macros=["NDEBUG"]),
    ]
    setup(
        name="alphatiger-search",
        ext_modules=cythonize(
            extensions,
            compiler_directives=CYTHON_DIRECTIVES,
            build_dir="build/cython",
        ),
    )
