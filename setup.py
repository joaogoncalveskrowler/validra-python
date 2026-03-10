from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as f:
    long_description = f.read()

setup(
    name="validra",
    version="1.0.0",
    author="Validra",
    author_email="contato@validra.api.br",
    description="SDK Python para a API de verificação de identidade Validra",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/joaogoncalveskrowler/validra-python",
    project_urls={
        "Documentação": "https://api.validra.api.br/docs",
        "Landing Page": "https://validra.api.br",
        "Código Fonte": "https://github.com/joaogoncalveskrowler/validra-python",
    },
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
    ],
    python_requires=">=3.8",
    install_requires=[
        "httpx>=0.24.0",
    ],
    keywords="kyc identity verification cpf cnh face biometrics brazil serpro validra",
)
