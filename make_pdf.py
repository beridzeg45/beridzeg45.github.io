import pandas as pd
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

df = pd.read_csv("data.csv")
c = canvas.Canvas("report.pdf", pagesize=A4)
c.setFont("Helvetica-Bold", 16)
c.drawString(50, 800, "Daily report")
c.setFont("Helvetica", 10)
c.drawString(50, 780, f"Rows scraped: {len(df)}")
c.save()
