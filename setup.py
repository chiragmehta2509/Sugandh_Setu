"""
Setup configuration for SugandhSetu Core Module
"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="sugandhsetu-core-module",
    version="1.0.0",
    author="SugandhSetu Team",
    author_email="team@sugandhsetu.com",
    description="Foundational infrastructure for AI-powered agricultural waste analysis platform",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/sugandhsetu/core-module",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
    ],
    python_requires=">=3.9",
    install_requires=[
        "psycopg2-binary>=2.9.9",
        "redis>=5.0.1",
        "bcrypt>=4.1.2",
        "cryptography>=41.0.7",
        "pytest>=7.4.3",
        "hypothesis>=6.92.1",
        "flask>=3.0.0",
    ],
    extras_require={
        "dev": [
            "pytest-cov>=4.1.0",
            "pytest-mock>=3.12.0",
            "black>=23.12.1",
            "flake8>=7.0.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "sugandhsetu-core=core_module.cli:main",
        ],
    },
)
