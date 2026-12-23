from io import BytesIO
from pathlib import Path
import sys
from zipfile import ZipFile
from xml.etree import ElementTree as ET


def extract(upload):
    data = upload.getvalue()
    kind = Path(upload.name).suffix.lower()
    if len(data) > 5 * 1024**2:
        raise ValueError("Maximum 5 Mo par fichier.")
    if kind == ".pdf":
        try:
            from pypdf import PdfReader
        except ModuleNotFoundError:
            bundle = str(Path(__file__).with_name("pdf_reader.zip"))
            if bundle not in sys.path:
                sys.path.append(bundle)
            from pypdf import PdfReader
        pdf = PdfReader(BytesIO(data))
        if pdf.is_encrypted or len(pdf.pages) > 40:
            raise ValueError("Choisissez un PDF non protégé de 40 pages maximum.")
        parts = []
        for page in pdf.pages:
            parts.append(page.extract_text())
            if sum(map(len, parts)) > 20000:
                raise ValueError("Le texte du PDF dépasse 20 000 caractères.")
        return "\n".join(parts)
    if kind == ".docx":
        with ZipFile(BytesIO(data)) as archive:
            with archive.open("word/document.xml") as stream:
                xml = stream.read(4000001)
        if len(xml)>4000000 or b"<!DOCTYPE" in xml.upper():
            raise ValueError("Document Word trop complexe.")
        root = ET.fromstring(xml)
        return "\n".join("".join(t.text or "" for t in p.findall(".//{*}t"))
                         for p in root.findall(".//{*}p"))
    if kind in {".txt", ".md", ".csv"}:
        return data.decode("utf-8-sig")
    raise ValueError("Format non pris en charge.")


def prepare(files, draft):
    if len(files)>5:
        raise ValueError("Joignez au maximum cinq fichiers.")
    parts = [draft.strip()] if draft.strip() else []
    names = ["Texte collé"] if parts else []
    for i, upload in enumerate(files, 1):
        try:
            text = extract(upload).strip()
        except Exception as exc:
            raise ValueError(f"Fichier {i} illisible. Vérifiez le format, la taille et l’encodage UTF-8.") from exc
        if not text or "\x00" in text:
            raise ValueError(f"Fichier {i} sans texte lisible. Les scans nécessitent une reconnaissance de texte.")
        parts.append(text)
        names.append(Path(upload.name).name)
    document = "\n\n---\n\n".join(parts)
    if len(document)>20000:
        raise ValueError("Limite de 20 000 caractères cumulés. Réduisez les documents.")
    return document, " · ".join(names)
