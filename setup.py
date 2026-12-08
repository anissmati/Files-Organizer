from setuptools import setup, find_packages

setup(
    name="smart-file-organizer",
    version="0.1.0",
    description="Automatically organize files in your Downloads folder",
    package_dir={"": "src"},
    packages=find_packages(where="src"),
    python_requires=">=3.8",
)