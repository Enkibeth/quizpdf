"""Génère un PDF entièrement fictif. ReportLab sert uniquement à cette démo."""
from pathlib import Path
from reportlab.pdfgen import canvas

path = Path(__file__).with_name('demo.pdf')
p = canvas.Canvas(str(path), invariant=1)
rows = [
    ('Q1 : Quelles propositions désignent des formats de fichier ?', False),
    ('A. PDF', True), ('B. JPG', True), ('C. Clavier', False),
    ('Q2 : Quel animal est un mammifère ?', False),
    ('A. Pigeon', False), ('B. Le chat', True), ('C. Sardine', False),
]
for i, (text, correct) in enumerate(rows):
    p.setFillColor('#008000' if correct else '#000000')
    p.drawString(55, 775-22*i, text)
p.save()
