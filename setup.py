import glob, os
import setuptools

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

# flat layout: every module lives in the repository root
skip = {"setup", "installMigration", "gprpy_main"} | {os.path.splitext(os.path.basename(f))[0] for f in glob.glob("example*.py") + glob.glob("test_*.py")}
modules = sorted(os.path.splitext(f)[0] for f in glob.glob("*.py") if os.path.splitext(f)[0] not in skip)
modules.append("gprpy_main")

setuptools.setup(
    name="gprpy-flat-3d-studio",
    version="1.0.14",
    author="Alain Plattner (GPRPy), 3D Studio by Harpreet Singh",
    description="GPRPy ground penetrating radar processing + 3D Studio (flat layout)",
    long_description=long_description,
    long_description_content_type="text/markdown",
    py_modules=modules,
    entry_points={"console_scripts": ["gprpy = gprpy_main:main",
                                       "gprpy-3d = studio3d_main:main"]},
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
    install_requires=["tqdm", "numpy", "scipy", "matplotlib", "Pmw", "pyevtk", "Pillow"],
)
