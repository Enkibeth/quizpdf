import json
import shutil
import unittest
from pathlib import Path
from quizpdf import extract, parse_xml

FIXTURES = Path(__file__).resolve().parents[1] / 'examples'

def doc(rows):
    return ('<pdf2xml><page><fontspec id="0" color="#000000"/>'
            '<fontspec id="1" color="#008000"/>' + ''.join(
            f'<text font="{f}">{text}</text>' for f, text in rows)
            + '</page></pdf2xml>').encode()

class QuizTests(unittest.TestCase):
    def run_rows(self, rows):
        return parse_xml(doc(rows), {'#008000'})

    def test_multiple_correct(self):
        q = self.run_rows([(0, 'Q1 : Texte'), (1, 'A. Vrai'), (0, 'B. Faux'), (1, 'C. Vrai')])
        self.assertEqual([x['correct'] for x in q[0]['options']], [True, False, True])

    def test_refuses_missing_key(self):
        with self.assertRaisesRegex(ValueError, 'un correct'):
            self.run_rows([(0, 'Q1 : Texte'), (0, 'A. Un'), (0, 'B. Deux')])

    def test_refuses_skipped_choice(self):
        with self.assertRaisesRegex(ValueError, 'B attendu'):
            self.run_rows([(0, 'Q1 : Texte'), (1, 'A. Un'), (0, 'C. Deux')])

    def test_refuses_unknown_font(self):
        with self.assertRaisesRegex(ValueError, 'indéterminée'):
            self.run_rows([(0, 'Q1 : Texte'), (2, 'A. Un'), (0, 'B. Deux')])

    def test_refuses_duplicate_question(self):
        with self.assertRaisesRegex(ValueError, 'répété'):
            self.run_rows([(0, 'Q1 : Texte'), (1, 'A. Un'), (0, 'B. Deux'), (0, 'Q1 : Encore')])

    def test_refuses_wrapped_line(self):
        with self.assertRaisesRegex(ValueError, 'ligne hors format'):
            self.run_rows([(0, 'Q1 : Texte'), (1, 'A. Un'), (0, 'B. Deux'), (0, 'et la suite')])

    def test_refuses_scan_without_text(self):
        with self.assertRaisesRegex(ValueError, 'Aucune question'):
            self.run_rows([])

    @unittest.skipUnless(shutil.which('pdftohtml'), 'Poppler nécessaire')
    def test_real_pdf_roundtrip(self):
        expected = json.loads((FIXTURES / 'demo.json').read_text())['questions']
        self.assertEqual(extract(FIXTURES / 'demo.pdf', {'#008000'}), expected)

if __name__ == '__main__':
    unittest.main()
