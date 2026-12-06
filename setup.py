from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as f:
    long_description = f.read()

setup(
    name="delta-lake-utils",
    version="2.0.0",
    author="Nalini Panwar",
    author_email="panwarnalini@gmail.com",
    description="Operational diagnostics and maintenance utilities for Delta Lake",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/panwarnalini-hub/delta-lake-utils",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    install_requires=["click>=8.1,<9", "pandas>=2.2,<3"],
    entry_points={"console_scripts": ["delta-utils=delta_utils.cli:cli"]},
    extras_require={
        "spark35": ["pyspark>=3.5,<3.6", "delta-spark>=3.2,<3.3"],
        "spark42": ["pyspark>=4.2,<4.3", "delta-spark>=4.4.1,<4.5"],
        "dev": ["pytest>=8.3,<9"],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Programming Language :: Python :: 3.13",
        "License :: OSI Approved :: MIT License",
    ],
    python_requires=">=3.10",
)