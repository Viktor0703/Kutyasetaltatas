import streamlit as st
import requests
import pandas as pd

API_URL = "http://localhost:8000"

st.set_page_config(page_title="Irányítópult", page_icon="📊")

if not st.session_state.get("volunteer_id"):
    st.error("Kérjük jelentkezz be!")
    st.stop()

st.title("📊 Irányítópult")

try:
    response = requests.get(f"{API_URL}/dogs/")
    if response.status_code == 200:
        dogs = response.json()

        st.subheader("Kutyák Sétálási Statisztikája")

        if dogs:
            data = []
            for dog in dogs:
                data.append(
                    {
                        "Kutya neve": dog["name"],
                        "Fajta": dog["breed"],
                        "Kennel szám": dog["kennel_number"],
                        "Séták száma": dog["walks_count"],
                        "Összes idő (perc)": dog["total_duration_minutes"],
                        "Összes idő (óra)": round(
                            dog["total_duration_minutes"] / 60, 2
                        ),
                        "Fontos infók": dog["important_info"] or "-",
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

            st.subheader("Aktív Séták")
            response_active = requests.get(f"{API_URL}/walks/active")
            if response_active.status_code == 200:
                active_walks = response_active.json()
                if active_walks:
                    for walk in active_walks:
                        dog = next((d for d in dogs if d["id"] == walk["dog_id"]), None)
                        if dog:
                            st.info(f"🚶 {dog['name']} " f"jelenleg sétál")
                else:
                    st.success("Jelenleg nincs aktív séta")
        else:
            st.warning("Nincs kutya az adatbázisban")
    else:
        st.error("Hiba az adatok lekérésekor")
except requests.exceptions.ConnectionError:
    st.error(
        "Nem sikerült kapcsolódni a szerverhez. " "Ellenőrizd, hogy fut-e a backend!"
    )
except Exception as e:
    st.error(f"Hiba: {str(e)}")
