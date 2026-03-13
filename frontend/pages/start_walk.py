import streamlit as st
import requests
from datetime import datetime
import time

API_URL = "http://localhost:8000"

st.set_page_config(page_title="Séta Indítása", page_icon="▶️")

if not st.session_state.get("volunteer_id"):
    st.error("Kérjük jelentkezz be!")
    time.sleep(2)
    st.switch_page("pages/login.py")

st.title("▶️ Séta Indítása")

try:
    dogs_response = requests.get(f"{API_URL}/dogs/")
    walkers_response = requests.get(f"{API_URL}/walkers/")

    if dogs_response.status_code != 200:
        st.error("Hiba a kutyák lekérésekor")
        st.stop()

    if walkers_response.status_code != 200:
        st.error("Hiba a sétáltatók lekérésekor")
        st.stop()

    dogs = dogs_response.json()
    walkers = walkers_response.json()

    active_walks_response = requests.get(f"{API_URL}/walks/active")
    active_dog_ids = (
        [w["dog_id"] for w in active_walks_response.json()]
        if active_walks_response.status_code == 200
        else []
    )

    available_dogs = [d for d in dogs if d["id"] not in active_dog_ids]

    if not available_dogs:
        st.warning("Nincs elérhető kutya")
        st.stop()

    st.subheader("Új Séta Indítása")

    dog_names = {d["id"]: d["name"] for d in available_dogs}
    selected_dog_id = st.selectbox(
        "Válassz egy kutyát:",
        options=list(dog_names.keys()),
        format_func=lambda x: dog_names[x],
        key="dog_select",
    )

    st.divider()

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Meglévő sétáltató")
        walker_names = {w["id"]: w["name"] for w in walkers}
        selected_walker_id = st.selectbox(
            "Válassz egy sétáltatót:",
            options=list(walker_names.keys()),
            format_func=lambda x: walker_names[x],
            key="walker_select",
        )

    with col2:
        st.subheader("Új Sétáltató")
        new_walker_option = st.checkbox("Új sétáltató hozzáadása")

    if new_walker_option:
        st.subheader("Új Sétáltató Adatai")
        col1, col2 = st.columns(2)
        with col1:
            new_walker_name = st.text_input("Sétáltató név:")
            new_walker_phone = st.text_input("Telefonszám:")
        with col2:
            new_walker_id_number = st.text_input("Személyi igazolvány száma:")

        if st.button("Új sétáltató létrehozása"):
            if not new_walker_name or not new_walker_phone or not new_walker_id_number:
                st.error("Kérjük tölts ki minden mezőt!")
            else:
                try:
                    response = requests.post(
                        f"{API_URL}/walkers/",
                        json={
                            "name": new_walker_name,
                            "phone": new_walker_phone,
                            "id_number": new_walker_id_number,
                        },
                    )
                    if response.status_code == 200:
                        new_walker = response.json()
                        st.success(f"Sétáltató létrehozva: " f"{new_walker['name']}")
                        st.session_state.new_walker_id = new_walker["id"]
                        st.rerun()
                    else:
                        st.error("Hiba a sétáltató " "létrehozásakor")
                except Exception as e:
                    st.error(f"Hiba: {str(e)}")
    else:
        st.session_state.new_walker_id = None

    st.divider()

    walker_id = st.session_state.get("new_walker_id") or selected_walker_id

    selected_dog = next((d for d in available_dogs if d["id"] == selected_dog_id), None)

    if selected_dog:
        st.info(
            f"**Kutya:** {selected_dog['name']} "
            f"({selected_dog['breed']}) - "
            f"Kennel: {selected_dog['kennel_number']}"
        )
        if selected_dog["important_info"]:
            st.warning(f"⚠️ Fontos: {selected_dog['important_info']}")

    if st.button("Séta Indítása", use_container_width=True, type="primary"):
        if not selected_dog_id or not walker_id:
            st.error("Kérjük válassz ki egy kutyát " "és egy sétáltatót!")
        else:
            try:
                response = requests.post(
                    f"{API_URL}/walks/start/" f"{st.session_state.volunteer_id}",
                    json={"dog_id": selected_dog_id, "walker_id": walker_id},
                )
                if response.status_code == 200:
                    walk = response.json()
                    st.success(
                        f"✅ Séta indítva! " f"Indulás ideje: " f"{walk['start_time']}"
                    )
                    st.session_state.new_walker_id = None
                    time.sleep(2)
                    st.switch_page("pages/dashboard.py")
                else:
                    st.error("Hiba a séta indításakor")
            except Exception as e:
                st.error(f"Hiba: {str(e)}")

except requests.exceptions.ConnectionError:
    st.error(
        "Nem sikerült kapcsolódni a szerverhez. " "Ellenőrizd, hogy fut-e a backend!"
    )
except Exception as e:
    st.error(f"Hiba: {str(e)}")
