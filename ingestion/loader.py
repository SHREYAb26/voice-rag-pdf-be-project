"""
ingestion/loader.py
-------------------
Handles loading of PDF and DOCX documents into LangChain Document objects.
Supports both single files and directories.
"""

import os
from pathlib import Path
from typing import List

from langchain_core.documents import Document


def load_pdf(file_path: str) -> List[Document]:
    """
    Load a PDF file using PyPDFLoader.

    Args:
        file_path: Absolute or relative path to the PDF file.

    Returns:
        List of LangChain Document objects (one per page).

    Raises:
        FileNotFoundError: If the file does not exist.
        ValueError: If the file is not a PDF.
    """
    from langchain_community.document_loaders import PyPDFLoader

    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")
    if path.suffix.lower() != ".pdf":
        raise ValueError(f"Expected a .pdf file, got: {path.suffix}")

    loader = PyPDFLoader(str(path))
    docs = loader.load()
    # Attach source metadata
    for doc in docs:
        doc.metadata["source_file"] = path.name
    return docs


def load_docx(file_path: str) -> List[Document]:
    """
    Load a DOCX file using Docx2txtLoader.

    Args:
        file_path: Absolute or relative path to the DOCX file.

    Returns:
        List of LangChain Document objects.

    Raises:
        FileNotFoundError: If the file does not exist.
        ValueError: If the file is not a DOCX.
    """
    from langchain_community.document_loaders import Docx2txtLoader

    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")
    if path.suffix.lower() not in (".docx", ".doc"):
        raise ValueError(f"Expected a .docx file, got: {path.suffix}")

    loader = Docx2txtLoader(str(path))
    docs = loader.load()
    for doc in docs:
        doc.metadata["source_file"] = path.name
    return docs


def load_document(file_path: str) -> List[Document]:
    """
    Dispatch to the correct loader based on file extension.

    Args:
        file_path: Path to a PDF or DOCX file.

    Returns:
        List of LangChain Document objects.

    Raises:
        ValueError: If the file type is unsupported.
    """
    ext = Path(file_path).suffix.lower()
    if ext == ".pdf":
        return load_pdf(file_path)
    elif ext in (".docx", ".doc"):
        return load_docx(file_path)
    else:
        raise ValueError(f"Unsupported file type: {ext}. Supported: .pdf, .docx")


def load_from_directory(directory: str) -> List[Document]:
    """
    Load all PDF and DOCX files from a directory.

    Args:
        directory: Path to a folder containing documents.

    Returns:
        Combined list of Document objects from all supported files.
    """
    dir_path = Path(directory)
    if not dir_path.is_dir():
        raise NotADirectoryError(f"Not a directory: {directory}")

    all_docs: List[Document] = []
    supported_extensions = (".pdf", ".docx", ".doc")

    for file_path in sorted(dir_path.iterdir()):
        if file_path.suffix.lower() in supported_extensions:
            try:
                docs = load_document(str(file_path))
                all_docs.extend(docs)
            except Exception as exc:
                print(f"[loader] Skipping {file_path.name}: {exc}")

    return all_docs
