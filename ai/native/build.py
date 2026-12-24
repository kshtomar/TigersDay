"""Build native search and its game dependency with python -m ai.native.build build_ext --inplace."""

from Cython.Build import cythonize
from setuptools import Extension, setup

from game.native.build import CYTHON_DIRECTIVES, SOURCE, game_extension


if __name__ == "__main__":
    game = game_extension()
    extensions = [
        game,
        # no fused multiply-add, so search arithmetic rounds exactly like Python, and assertions stay on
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
