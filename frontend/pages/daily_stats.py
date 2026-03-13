import streamlit as st
import requests
import pandas as pd
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib import colors
from io import BytesIO

API_URL = "http://localhost:8000"

st.set_page_config(page_title="Napi Statisztika", page_icon="📈")

if not st.session_state.get("volunteer_id"):
    st.error("Kérjük jelentkezz be!")
    st.stop()

st.title("📈 Napi Statisztika")

try:
    dogs_response = requests.get(f"{API_URL}/dogs/")

    if dogs_response.status_code != 200:
        st.error("Hiba az adatok lekérésekor")
        st.stop()

    dogs = dogs_response.json()

    if not dogs:
        st.warning("Nincs kutya az adatbázisban")
        st.stop()

    st.subheader("Kutyák Napi Statisztikája")

    data = []
    for dog in dogs:
        data.append(
            {
                "Kutya neve": dog["name"],
                "Fajta": dog["breed"],
                "Kennel": dog["kennel_number"],
                "Séták száma": dog["walks_count"],
                "Összes idő (perc)": dog["total_duration_minutes"],
                "Összes idő (óra)": round(dog["total_duration_minutes"] / 60, 2),
            }
        )

    df = pd.DataFrame(data)
    st.dataframe(df, use_container_width=True)

    st.divider()

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Összes kutya", len(dogs))
    with col2:
        total_walks = sum(d["walks_count"] for d in dogs)
        st.metric("Összes séta", total_walks)
    with col3:
        total_minutes = sum(d["total_duration_minutes"] for d in dogs)
        total_hours = round(total_minutes / 60, 2)
        st.metric("Összes idő (óra)", total_hours)

    st.divider()

    if st.button("📥 PDF Letöltés", use_container_width=True, type="primary"):
        buffer = BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=letter,
            rightMargin=0.5 * inch,
            leftMargin=0.5 * inch,
            topMargin=0.5 * inch,
            bottomMargin=0.5 * inch,
        )

        story = []
        styles = getSampleStyleSheet()

        title = Paragraph(
            f"<b>Kutyasétáltatás Napi Statisztikája"
            f"</b><br/>{datetime.now().strftime('%Y-%m-%d')}",
            styles["Title"],
        )
        story.append(title)
        story.append(Spacer(1, 0.2 * inch))

        table_data = [
            ["Kutya neve", "Fajta", "Kennel", "Séták száma", "Összes idő (óra)"]
        ]

        for _, row in df.iterrows():
            table_data.append(
                [
                    row["Kutya neve"],
                    row["Fajta"],
                    row["Kennel"],
                    str(row["Séták száma"]),
                    str(row["Összes idő (óra)"]),
                ]
            )

        table = Table(table_data)
        table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.grey),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
                    ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, 0), 10),
                    ("BOTTOMPADDING", (0, 0), (-1, 0), 12),
                    ("BACKGROUND", (0, 1), (-1, -1), colors.beige),
                    ("GRID", (0, 0), (-1, -1), 1, colors.black),
                ]
            )
        )

        story.append(table)
        story.append(Spacer(1, 0.3 * inch))

        summary_text = (
            f"<b>Összefoglalás:</b><br/>"
            f"Összes kutya: {len(dogs)}<br/>"
            f"Összes séta: {sum(d['walks_count'] for d in dogs)}"
            f"<br/>"
            f"Összes idő: {round(sum(d['total_duration_minutes'] for d in dogs) / 60, 2)} óra"
        )
        story.append(Paragraph(summary_text, styles["Normal"]))

        doc.build(story)
        buffer.seek(0)

        st.download_button(
            label="Letöltés PDF-ként",
            data=buffer.getvalue(),
            file_name=(
                f"napi_statisztika_" f"{datetime.now().strftime('%Y-%m-%d')}.pdf"
            ),
            mime="application/pdf",
        )

        st.success("PDF generálva!")

except requests.exceptions.ConnectionError:
    st.error(
        "Nem sikerült kapcsolódni a szerverhez. " "Ellenőrizd, hogy fut-e a backend!"
    )
except Exception as e:
    st.error(f"Hiba: {str(e)}")
