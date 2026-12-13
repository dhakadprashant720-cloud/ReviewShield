from setuptools import find_packages, setup

with open("requirements.txt", encoding="utf-8") as f:
    requirements = [r.strip() for r in f if r.strip() and not r.startswith(("#", "-e"))]

setup(
    name="reviewshield",
    version="1.0.0",
    description="Fake review detection: ML model, REST API and Chrome extension",
    author="Prashant Dhakad",
    author_email="dhakadprashant720@gmail.com",
    packages=find_packages(include=["src", "src.*", "app"]),
    install_requires=requirements,
    python_requires=">=3.10",
)
