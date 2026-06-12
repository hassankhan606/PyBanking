from setuptools import setup, find_packages

setup(
    name="pybank",
    version="1.0.0",
    description="Personal Digital Bank & Finance Tracker",
    author="Your Name",
    author_email="your@email.com",
    url="https://github.com/yourname/PyBank",
    packages=find_packages(),
    python_requires=">=3.10",
    install_requires=[
        "rich>=13.0",
        "requests>=2.31",
        "matplotlib>=3.7",
        "pandas>=2.0",
    ],
    entry_points={
        "console_scripts": [
            "pybank=bank:main",
        ],
    },
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Topic :: Office/Business :: Financial",
    ],
)
