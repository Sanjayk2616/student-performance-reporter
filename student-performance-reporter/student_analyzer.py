import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from student_report import generate_report_bytes  # PDF generator

# ---------------- Email Function ---------------- #
def send_email_with_report(receiver_email, pdf_bytes, subject="Student Performance Report"):
    sender_email = "sanjaykothapalli26@gmail.com"
    sender_password = "jwfadecdmuwxprlx"  # Replace with your 16-char Google App Password

    try:
        msg = MIMEMultipart()
        msg['From'] = sender_email
        msg['To'] = receiver_email
        msg['Subject'] = subject

        body = "Hello,\n\nPlease find attached the student performance report.\n\nBest regards."
        msg.attach(MIMEText(body, 'plain'))

        part = MIMEBase('application', 'octet-stream')
        part.set_payload(pdf_bytes)
        encoders.encode_base64(part)
        part.add_header('Content-Disposition', 'attachment; filename="student_report.pdf"')
        msg.attach(part)

        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(sender_email, sender_password)
        server.send_message(msg)
        server.quit()

        return True
    except Exception as e:
        st.error(f"❌ Failed to send email: {e}")
        return False

# ---------------- Streamlit App ---------------- #
st.title("📊 Student Performance Reporter")

uploaded_file = st.file_uploader("Upload Excel or CSV file", type=["xlsx", "csv"])
pass_mark = st.number_input("Pass mark", min_value=0, max_value=100, value=40)

if uploaded_file:
    # Load data
    df = pd.read_excel(uploaded_file) if uploaded_file.name.endswith(".xlsx") else pd.read_csv(uploaded_file)

    # Validate required columns
    if "Name" not in df.columns or not any(col.lower() in ("score", "marks") for col in df.columns):
        st.error("File must have 'Name' and a numeric column named 'Score' or 'Marks'.")
    else:
        # Normalize column name
        if "Score" in df.columns:
            df.rename(columns={"Score": "Marks"}, inplace=True)
        elif "score" in df.columns:
            df.rename(columns={"score": "Marks"}, inplace=True)

        # Summary stats
        st.markdown("### Summary")
        st.write({
            "Average": df["Marks"].mean(),
            "Median": df["Marks"].median(),
            "Std Dev": df["Marks"].std()
        })

        # Bar chart
        fig, ax = plt.subplots()
        df.sort_values("Marks", ascending=False).plot.bar(x="Name", y="Marks", ax=ax, legend=False)
        plt.xticks(rotation=45)
        st.pyplot(fig)

        # Generate PDF
        pdf_bytes = generate_report_bytes(df, pass_mark=int(pass_mark))

        # Download button
        st.download_button(
            "📥 Download PDF Report",
            data=pdf_bytes,
            file_name="Student_Report.pdf",
            mime="application/pdf"
        )

        # Email option
        receiver_email = st.text_input("Enter recipient email to send the report")
        if st.button("📧 Send Report via Email"):
            if receiver_email:
                if send_email_with_report(receiver_email, pdf_bytes):
                    st.success(f"✅ Report sent successfully to {receiver_email}")
            else:
                st.error("Please enter a valid email address.")
