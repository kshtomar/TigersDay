"""Build native search and its game dependency with python -m ai.build build_ext --inplace."""

from pathlib import Path

from Cython.Build import cythonize
from setuptools import Extension, setup

from game.native.build import CYTHON_DIRECTIVES, game_extension


if __name__ == "__main__":
    native = Path("build/native/ai")
    native.mkdir(parents=True, exist_ok=True)
    # ai/mcts.py compiles as ai._mcts so the reference search stays importable
    (native / "_mcts.py").write_text(Path("ai/mcts.py").read_text())
    (native / "_mcts.pxd").write_text(Path("ai/_mcts.pxd").read_text())
    game = game_extension()
    extensions = [
        game,
        Extension("ai._policy", ["ai/_policy.pyx", "ai/policy.c"],
                  include_dirs=[*game.include_dirs, "ai"], depends=game.depends, extra_compile_args=["-O3"]),
        Extension("ai._mcts", [str(native / "_mcts.py")],
                  include_dirs=game.include_dirs, depends=game.depends, extra_compile_args=["-O3", "-ffp-contract=off"]),
    ]
    setup(
        name="alphatiger-search",
        ext_modules=cythonize(
            extensions,
            compiler_directives=CYTHON_DIRECTIVES,
            build_dir="build/cython",
        ),
    )
