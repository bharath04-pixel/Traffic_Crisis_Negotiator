from setuptools import find_packages, setup

setup(
    name="traffic_crisis_negotiator",
    version="0.1.0",
    description="A prototype multi-agent AI system for autonomous traffic crisis management.",
    author="Bharath",
    packages=find_packages(),
    python_requires=">=3.11",
    install_requires=[
        "python-docx",
    ],
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
)
