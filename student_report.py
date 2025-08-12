import pandas as pd
import matplotlib.pyplot as plt
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
import io

def plot_to_png_bytes(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format="png", bbox_inches="tight")
    plt.close(fig)
    buf.seek(0)
    return buf.read()

def generate_report_bytes(df, pass_mark=40):
    # ensure Marks column exists
    if "Marks" not in df.columns:
        if "Score" in df.columns: df.rename(columns={"Score":"Marks"}, inplace=True)
    # compute
    avg = df["Marks"].mean()
    median = df["Marks"].median()
    std = df["Marks"].std()
    highest = df["Marks"].max()
    lowest = df["Marks"].min()
    topper = df.loc[df["Marks"].idxmax(), "Name"]

    # bar chart
    fig1, ax1 = plt.subplots(figsize=(6,3))
    df.sort_values("Marks", ascending=False).plot.bar(x="Name", y="Marks", ax=ax1, legend=False)
    plt.xticks(rotation=45)
    bar_bytes = plot_to_png_bytes(fig1)

    # pie chart for grade buckets
    def grade(s):
        if s>=85: return "A"
        if s>=70: return "B"
        if s>=55: return "C"
        if s>=pass_mark: return "D"
        return "F"
    df["Grade"] = df["Marks"].apply(grade)
    grade_counts = df["Grade"].value_counts().reindex(["A","B","C","D","F"]).fillna(0)
    fig2, ax2 = plt.subplots(figsize=(4,4))
    ax2.pie(grade_counts, labels=grade_counts.index, autopct="%1.1f%%")
    pie_bytes = plot_to_png_bytes(fig2)

    # build PDF in memory
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    styles = getSampleStyleSheet()
    elems = []
    elems.append(Paragraph("Student Performance Report", styles["Title"]))
    elems.append(Spacer(1,12))
    summary_html = f"""
    <b>Average:</b> {avg:.2f} <br/>
    <b>Median:</b> {median:.2f} <br/>
    <b>Std dev:</b> {std:.2f} <br/>
    <b>Highest:</b> {highest} (by {topper}) <br/>
    <b>Lowest:</b> {lowest} <br/>
    """
    elems.append(Paragraph(summary_html, styles["Normal"]))
    elems.append(Spacer(1,12))

    # images: must write png bytes to BytesIO and pass to reportlab Image
    bar_io = io.BytesIO(bar_bytes)
    pie_io = io.BytesIO(pie_bytes)
    elems.append(Image(bar_io, width=400, height=200))
    elems.append(Spacer(1,12))
    elems.append(Image(pie_io, width=300, height=300))
    elems.append(Spacer(1,12))

    # table
    table_data = [df.columns.tolist()] + df.values.tolist()
    t = Table(table_data)
    t.setStyle(TableStyle([
        ('BACKGROUND',(0,0),(-1,0), colors.lightblue),
        ('GRID',(0,0),(-1,-1),1,colors.black),
        ('ALIGN',(0,0),(-1,-1),'CENTER')
    ]))
    elems.append(t)
    doc.build(elems)

    buffer.seek(0)
    return buffer.read()