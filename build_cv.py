"""Generate CV_Dikmen.pdf with ReportLab, pypdf, and Windows Calibri/Georgia fonts."""

from contextlib import contextmanager
from io import BytesIO
from pathlib import Path

from pypdf import PdfReader, PdfWriter
from pypdf.generic import (
    ArrayObject, BooleanObject, DictionaryObject, NameObject, NumberObject, TextStringObject,
)
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph


outdir = Path(__file__).resolve().parent
fonts = Path("C:/Windows/Fonts")
for face, filename in (
    ("Text", "calibri.ttf"), ("TextBold", "calibrib.ttf"),
    ("TextItalic", "calibrii.ttf"), ("Display", "georgia.ttf"),
):
    pdfmetrics.registerFont(TTFont(face, str(fonts / filename)))
pdfmetrics.registerFontFamily("Text", normal="Text", bold="TextBold", italic="TextItalic")

width, height = A4
left, right = 47.0, width - 47.0
navy = colors.HexColor("#122F48")
ink = colors.HexColor("#253747")
muted = colors.HexColor("#4A6071")
blue = colors.HexColor("#005D83")
rule = colors.HexColor("#C1D4DD")
stream = BytesIO()
c = canvas.Canvas(stream, pagesize=A4, pageCompression=1, pdfVersion=(1, 7), lang="en")
c.setAuthor("İsmail Can Dikmen")
c.setTitle("İsmail Can Dikmen | Professional CV")
c.setSubject("Professional experience, selected research and education")
c.setCreator("ReportLab")
structure = []


@contextmanager
def marked(role, link=None):
    mcid = len(structure)
    structure.append((role, link))
    c.addLiteral(f"/{role} <</MCID {mcid}>> BDC")
    yield
    c.addLiteral("EMC")


def text_at(text, x, baseline, face, size, color):
    c.setFont(face, size)
    c.setFillColor(color)
    c.drawString(x, height - baseline, text)
    return x + pdfmetrics.stringWidth(text, face, size)


def hairline(x1, x2, baseline, color=rule, weight=0.55):
    c.addLiteral("/Artifact BMC")
    c.setStrokeColor(color)
    c.setLineWidth(weight)
    c.line(x1, height - baseline, x2, height - baseline)
    c.addLiteral("EMC")


def paragraph(top, markup, size=11.5, leading=15.1):
    style = ParagraphStyle("CV", fontName="Text", fontSize=size, leading=leading,
                           textColor=ink, splitLongWords=False)
    item = Paragraph(markup, style)
    _, depth = item.wrap(right - left, height)
    with marked("P"):
        item.drawOn(c, left, height - top - depth)
    return top + depth


def section(top, label):
    with marked("H2"):
        end = text_at(label, left, top + 15, "Display", 16.6, navy)
    hairline(end + 15, right, top + 10)
    return top + 28


def dated_row(top, title, place, date, compact=False):
    size = 11.3 if compact else 12.4
    baseline = top + size
    with marked("P" if compact else "H3"):
        after = text_at(title, left, baseline, "TextBold", size, navy)
        after = text_at("  ·  " + place, after, baseline, "Text", size, ink)
        date_x = right - pdfmetrics.stringWidth(date, "Text", 10.5)
        assert after + 12 < date_x, f"Row too long: {title}"
        text_at(date, date_x, baseline, "Text", 10.5, muted)
    return baseline + 5


with marked("H1"):
    text_at("İsmail Can Dikmen, PhD", left, 76, "Display", 32.5, navy)
with marked("P"):
    text_at("Assistant Professor of Electrical and Electronics Engineering",
            left, 101, "TextBold", 14.4, ink)
with marked("P"):
    text_at("İstinye University  ·  İstanbul, Türkiye  ·  IEEE Senior Member",
            left, 119, "Text", 12.0, muted)

contacts = (
    ("can.dikmen@istinye.edu.tr", "mailto:can.dikmen@istinye.edu.tr"),
    ("candikmen.com", "https://candikmen.com/"),
    ("Google Scholar", "https://scholar.google.com/citations?user=c4OrnOQAAAAJ"),
    ("GitHub", "https://github.com/DrCanD"),
    ("LinkedIn", "https://www.linkedin.com/in/can-dikmen/"),
)
x = left
for label, uri in contacts:
    with marked("Link", uri):
        end = text_at(label, x, 142, "Text", 11.0, blue)
        c.linkURL(uri, (x, height - 145, end, height - 132), thickness=0)
    hairline(x, end, 143.9, color=blue, weight=0.35)
    x = end + 17
assert x - 17 < right

hairline(left, right, 159)
top = paragraph(172, "I design low-power systems for electric vehicles and sensors. I use spiking neural networks and FPGA hardware to estimate battery state and classify signals in real time.", 12.3, 16.2)
top = section(top + 22, "Selected experience")

top = dated_row(top, "Assistant Professor", "İstinye University", "Jan 2026 - present")
top = paragraph(top, "Lead a TÜBİTAK 3501 project on low-power radar classification (126E737). Taught an IEEE PES workshop on estimating battery health from NASA cycling data in November 2026.")
top = dated_row(top + 12, "Mobility Technologies Lead", "TEMSA Skoda Sabancı R&D Center", "Jun 2023 - Feb 2025")
top = paragraph(top, "Led vehicle simulations and co-designed ZeroTech Academy, an electric vehicle training program in three countries. Average scores were 59.5/100 before training (315 responses) and 70.2/100 afterward (314 responses).")
top = dated_row(top + 12, "Lecturer and Department Head", "İnönü University", "2020 - 2023")
top = paragraph(top, "Headed the Electrical and Energy Department from 2021 to 2023 and established a virtual lab for electric vehicle maintenance training.")

top = dated_row(top + 12, "Co-founder", "SusTech R&D", "2018 - 2019", compact=True)
top = paragraph(top, "Developed an adaptive battery management system with TÜBİTAK entrepreneurship funding.")
top = dated_row(top + 9, "Lead Engineer", "MOTAŞ, Malatya public transit operator", "2015 - 2017", compact=True)
top = paragraph(top, "Oversaw fleet maintenance and supervised up to 56 staff.")
top = dated_row(top + 9, "Search and Rescue Pilot", "Turkish Air Force", "2002 - 2014", compact=True)

top = section(top + 19, "Research and patents")
top = paragraph(top, "Published a low-energy method for estimating electric vehicle battery state in <i>IEEE Transactions on Transportation Electrification</i> (2026).")
top = paragraph(top + 6, "Named inventor on three granted Turkish battery patents. The latest of three applications filed in 2026 covers a digital receiver with a spiking front end (TR 2026/021734).")

top = section(top + 19, "Education")
top = dated_row(top, "PhD, Electrical and Electronics Engineering", "İnönü University", "2022", compact=True)
top = dated_row(top + 2, "MSc, Electronic Engineering", "Aeronautics and Space Technologies Institute", "2009", compact=True)
top = dated_row(top + 2, "BSc, Electronic Engineering", "Turkish Air Force Academy", "2002", compact=True)

assert top < height - 58, f"Body ends too close to footer at {top:.1f}"
hairline(left, right, height - 48)
with marked("P"):
    text_at("Updated December 2026", left, height - 33, "Text", 9.5, muted)
c.showPage()
c.save()

# Connect the marked text and link annotations to the PDF's logical reading order.
stream.seek(0)
writer = PdfWriter(clone_from=PdfReader(stream))
writer.pdf_header = "%PDF-1.7"
page = writer.pages[0]
root = writer.root_object
N = NameObject
tree = DictionaryObject({N("/Type"): N("/StructTreeRoot")})
tree_ref = writer._add_object(tree)
doc = DictionaryObject({N("/Type"): N("/StructElem"), N("/S"): N("/Document"),
                        N("/P"): tree_ref, N("/K"): ArrayObject()})
doc_ref = writer._add_object(doc)
tree[N("/K")] = doc_ref
root[N("/StructTreeRoot")] = tree_ref
root[N("/MarkInfo")] = DictionaryObject({N("/Marked"): BooleanObject(True)})
root[N("/Lang")] = TextStringObject("en")
root[N("/ViewerPreferences")] = DictionaryObject({N("/DisplayDocTitle"): BooleanObject(True)})
page[N("/StructParents")] = NumberObject(0)
page[N("/Tabs")] = N("/S")
annotations = {a.get_object()["/A"]["/URI"]: a for a in page["/Annots"]}
parent_for_mcid = ArrayObject()
numbers = ArrayObject([NumberObject(0), parent_for_mcid])
contact_group = None
for mcid, (role, uri) in enumerate(structure):
    if uri and contact_group is None:
        contact_group = DictionaryObject({N("/Type"): N("/StructElem"), N("/S"): N("/P"),
                                          N("/P"): doc_ref, N("/K"): ArrayObject()})
        doc[N("/K")].append(writer._add_object(contact_group))
    elem = DictionaryObject({N("/Type"): N("/StructElem"), N("/S"): N("/" + role),
                             N("/P"): contact_group.indirect_reference if uri else doc_ref,
                             N("/Pg"): page.indirect_reference,
                             N("/K"): NumberObject(mcid)})
    ref = writer._add_object(elem)
    if uri:
        annot = annotations[uri]
        key = len(numbers) // 2
        annot.get_object()[N("/StructParent")] = NumberObject(key)
        annot.get_object()[N("/Contents")] = TextStringObject(next(label for label, address in contacts if address == uri))
        elem[N("/K")] = ArrayObject([NumberObject(mcid), DictionaryObject({
            N("/Type"): N("/OBJR"), N("/Obj"): annot, N("/Pg"): page.indirect_reference})])
        numbers.extend([NumberObject(key), ref])
    parent_for_mcid.append(ref)
    (contact_group if uri else doc)[N("/K")].append(ref)
tree[N("/ParentTree")] = writer._add_object(DictionaryObject({N("/Nums"): numbers}))
tree[N("/ParentTreeNextKey")] = NumberObject(len(numbers) // 2)
with (outdir / "CV_Dikmen.pdf").open("wb") as output:
    writer.write(output)
print(f"One A4 page. Body ends at {top:.1f} pt, footer starts at {height - 48:.1f} pt.")
