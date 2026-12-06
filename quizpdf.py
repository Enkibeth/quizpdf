"""Convertit localement des QCM textuels à format explicite, sans OCR ni API."""
import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from xml.etree import ElementTree as ET

QUESTION = re.compile(r'^Q(?:CM)?\s*(\d{1,5})\s*[:.)-]\s*(\S.*)$', re.I)
CHOICE = re.compile(r'^([A-H])\s*[.)]\s*(\S.*)$')
SIZE_LIMIT = 12 * 1024 * 1024

def parse_xml(data: bytes, correct_colors: set[str]) -> list[dict]:
    root = ET.fromstring(data)
    if root.tag != 'pdf2xml':
        raise ValueError('Sortie Poppler XML non reconnue.')
    results, used = [], set()
    q = None
    def flush():
        if q is None:
            return
        options = q['options']
        if len(options) < 2 or not any(c['correct'] for c in options) or all(c['correct'] for c in options):
            raise ValueError(f"{q['id']} : il faut au moins deux choix, dont un correct et un incorrect.")
        results.append(q)
    for page in root.findall('page'):
        fonts = {f.get('id'): f.get('color', '').lower() for f in page.findall('fontspec')}
        for row in page.findall('text'):
            text = ' '.join(''.join(row.itertext()).split())
            if not text:
                continue
            if (m := QUESTION.fullmatch(text)):
                flush()
                identifier = f'q{int(m[1])}'
                if identifier in used:
                    raise ValueError(f'Identifiant répété : {identifier}.')
                used.add(identifier)
                q = {'id': identifier, 'stem': m[2], 'options': []}
            elif q is None:
                continue
            elif (m := CHOICE.fullmatch(text)):
                expected = chr(65 + len(q['options']))
                if m[1] != expected:
                    raise ValueError(f"{q['id']} : choix {m[1]}, {expected} attendu.")
                color = fonts.get(row.get('font'), '')
                if not re.fullmatch(r'#[0-9a-f]{6}', color):
                    raise ValueError(f"{q['id']}, choix {m[1]} : couleur de texte indéterminée.")
                q['options'].append({'id': m[1], 'text': m[2], 'correct': color in correct_colors})
            else:
                raise ValueError(f"{q['id']} : ligne hors format. Une question ou un choix par ligne.")
    flush()
    if not results:
        raise ValueError('Aucune question reconnue. PDF textuel requis ; OCR non inclus.')
    return results

def extract(path: Path, colors: set[str]) -> list[dict]:
    path = path.resolve(strict=True)
    if not path.is_file() or path.suffix.lower() != '.pdf' or path.stat().st_size > SIZE_LIMIT:
        raise ValueError('Fournis un fichier PDF de 12 Mio maximum.')
    executable = shutil.which('pdftohtml')
    if not executable:
        raise ValueError('pdftohtml est introuvable. Installe Poppler (poppler-utils sur Debian/Ubuntu).')
    with tempfile.TemporaryDirectory(prefix='quizpdf-') as tmp:
        target = Path(tmp) / 'questions.xml'
        result = subprocess.run([executable, '-xml', '-i', '-enc', 'UTF-8', str(path), str(target)],
                                cwd=tmp, capture_output=True, timeout=30, check=False)
        if result.returncode or not target.is_file() or target.stat().st_size > SIZE_LIMIT:
            raise ValueError('Pas de PDF textuel exploitable ou document trop volumineux.')
        return parse_xml(target.read_bytes(), colors)

def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('pdf', type=Path)
    p.add_argument('--correct-color', action='append', metavar='#RRGGBB',
                   help='couleur exacte des choix corrects ; répétable. Défaut : #008000')
    a = p.parse_args()
    colors = {s.lower() for s in a.correct_color or ['#008000']}
    if any(not re.fullmatch(r'#[0-9a-f]{6}', c) for c in colors):
        p.error('Les couleurs doivent être au format #RRGGBB.')
    try:
        questions = extract(a.pdf, colors)
    except (ValueError, OSError, subprocess.TimeoutExpired, ET.ParseError) as error:
        print(f'quizpdf : {error}', file=sys.stderr)
        return 2
    print(json.dumps({'schema_version': 1, 'questions': questions}, ensure_ascii=False, indent=2))
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
