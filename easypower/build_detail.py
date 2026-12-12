"""Draw the three fault study paths on one landscape letter sheet."""
from pathlib import Path

from reportlab.lib.colors import HexColor, white
from reportlab.lib.pagesizes import landscape, letter
from reportlab.pdfgen import canvas


def draw(path):
    sheet = canvas.Canvas(str(path), pagesize=landscape(letter), invariant=1)
    sheet.setTitle("PS-01 | Fault study one line detail")
    ink = HexColor("#193144")
    blue = HexColor("#155A7C")
    green = HexColor("#147163")

    def label(x, y, value, size=11, bold=False, color=ink):
        sheet.setFillColor(color)
        sheet.setFont("Helvetica-Bold" if bold else "Helvetica", size)
        sheet.drawString(x, y, value)

    def line(x, y1, y2, color):
        sheet.setStrokeColor(color)
        sheet.setLineWidth(1.6)
        sheet.line(x, y1, x, y2)

    def transformer(x, y, color):
        sheet.setStrokeColor(color)
        sheet.setFillColor(white)
        for cy in (y + 5, y - 5):
            sheet.circle(x, cy, 8, stroke=1, fill=1)

    def breaker(x, y, color):
        sheet.setStrokeColor(color)
        sheet.setFillColor(white)
        sheet.rect(x - 5, y - 6, 10, 12, stroke=1, fill=1)
        sheet.line(x - 4, y - 5, x + 4, y + 5)

    def bus(x, y, name, volts, fault, color):
        sheet.setStrokeColor(color)
        sheet.setLineWidth(4)
        sheet.line(x - 14, y, x + 16, y)
        label(x + 28, y + 2, name + "   /   " + volts, 14, True, color)
        label(x + 28, y - 15, fault + " kA symmetrical", 11)

    label(36, 566, "Fault study one line detail", 25, True)
    label(36, 543, "Campus science building   /   Selected source paths and half cycle three phase fault currents")
    sheet.setStrokeColor(ink)
    sheet.line(36, 522, 756, 522)
    label(36, 495, "S1-MAX   /   Maximum utility", 16, True, blue)
    label(418, 495, "S3-GEN   /   Standby generator", 16, True, green)
    x = 60
    line(x, 461, 111, blue)
    bus(x, 461, "CAMPUS-13.2", "13.2 kV", "11.07", blue)
    breaker(x, 415, blue)
    label(88, 411, "52-F feeder breaker  /  C-1 to LIS-1")
    label(88, 387, "F-T1 primary fuse, 150E")
    sheet.rect(x - 3, 385, 6, 12, fill=0)
    transformer(x, 357, blue)
    label(88, 354, "T-1   /   2,000 kVA   /   13.2 to 0.48 kV")
    breaker(x, 320, blue)
    label(88, 316, "MAIN-1   /   3,000 A")
    bus(x, 282, "MSG-1", "480 V", "39.92", blue)
    breaker(x, 234, blue)
    label(88, 230, "CB-T2   /   C-T2 primary feeder")
    transformer(x, 193, blue)
    label(88, 189, "T-2   /   300 kVA   /   480 to 208 V")
    breaker(x, 153, blue)
    label(88, 149, "C-DP2 secondary feeder   /   MAIN-DP2")
    bus(x, 111, "DP-2", "208 V", "14.40", blue)

    x = 443
    line(x, 458, 282, green)
    sheet.setStrokeColor(green)
    sheet.setFillColor(white)
    sheet.circle(x, 456, 13, fill=1)
    label(x - 5, 452, "G", 13, True, green)
    label(471, 455, "G1-GEN   /   625 kVA, 480 V", 14, True)
    label(471, 436, "500 kW at rated power factor 0.80")
    breaker(x, 390, green)
    label(471, 386, "CB-G1   /   800 A")
    label(471, 356, "G-1 output bus")
    label(471, 327, "C-G1   /   75 ft to standby switchboard")
    bus(x, 282, "EDP-1", "480 V", "4.24", green)
    line(x, 282, 225, green)
    sheet.line(x - 5, 232, x, 225)
    sheet.line(x + 5, 232, x, 225)
    label(471, 231, "To emergency inputs of transfer switches")
    label(471, 213, "ATS-LS, ATS-SB and ATS-OS")
    label(418, 155, "Switch positions", 12, True)
    label(418, 136, "S1: normal inputs selected. Generator offline.")
    label(418, 118, "S3: emergency inputs selected. Utility offline.")
    sheet.setStrokeColor(ink)
    sheet.line(36, 70, 756, 70)
    label(36, 49, "PS-01   /   Detail 1", 11, True)
    label(190, 49, "EasyPower ANSI momentary results. Other branches appear on the full one line.", 10)
    label(36, 30, "Fictional system   /   Portfolio study", 9)
    sheet.save()


if __name__ == "__main__":
    draw(Path(__file__).with_name("one-line-detail.pdf"))
