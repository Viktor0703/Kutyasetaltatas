import streamlit as st
import requests
import time

API_URL = "http://localhost:8000"

st.set_page_config(page_title="Séta Befejezése", page_icon="⏹️")

if not st.session_state.get("volunteer_id"):
    st.error("Kérjük jelentkezz be!")
    st.stop()

st.title("⏹️ Séta Befejezése")

try:
    active_walks_response = requests.get(f"{API_URL}/walks/active")
    dogs_response = requests.get(f"{API_URL}/dogs/")
    walkers_response = requests.get(f"{API_URL}/walkers/")

    if active_walks_response.status_code != 200:
        st.error("Hiba az aktív séták lekérésekor")
        st.stop()

    active_walks = active_walks_response.json()
    dogs = dogs_response.json()
    walkers = walkers_response.json()

    if not active_walks:
        st.info("Jelenleg nincsenek aktív séták")
        st.stop()

    st.subheader("Aktív Séták")

    dog_dict = {d["id"]: d for d in dogs}
    walker_dict = {w["id"]: w for w in walkers}

    active_dog_options = {}
    for walk in active_walks:
        dog = dog_dict.get(walk["dog_id"])
        walker = walker_dict.get(walk["walker_id"])
        if dog and walker:
            active_dog_options[walk["dog_id"]] = (
                f"{dog['name']} - " f"Sétáltató: {walker['name']}"
            )

    selected_dog_id = st.selectbox(
        "Válassz egy kutyát a befejezéshez:",
        options=list(active_dog_options.keys()),
        format_func=lambda x: active_dog_options[x],
        key="end_dog_select",
    )

    if selected_dog_id:
        selected_walk = next(
            (w for w in active_walks if w["dog_id"] == selected_dog_id), None
        )
        selected_dog = dog_dict.get(selected_dog_id)
        selected_walker = walker_dict.get(selected_walk["walker_id"])

        if selected_dog and selected_walker:
            col1, col2 = st.columns(2)
            with col1:
                st.info(f"**Kutya:** {selected_dog['name']}")
            with col2:
                st.info(f"**Sétáltató:** " f"{selected_walker['name']}")

            start_time_str = selected_walk["start_time"]
            st.caption(f"Séta indulása: {start_time_str}")

            if st.button("Séta Befejezése", use_container_width=True, type="primary"):
                try:
                    response = requests.post(
                        f"{API_URL}/walks/end/" f"{st.session_state.volunteer_id}",
                        json={"dog_id": selected_dog_id},
                    )
                    if response.status_code == 200:
                        walk_data = response.json()
                        duration = walk_data["duration_minutes"]
                        st.success(
                            f"✅ Séta befejeződött! " f"Időtartam: {duration} perc"
                        )
                        time.sleep(2)
                        st.switch_page("pages/dashboard.py")
                        # st.rerun()
                    else:
                        st.error("Hiba a séta befejezésekor")
                except Exception as e:
                    st.error(f"Hiba: {str(e)}")

except requests.exceptions.ConnectionError:
    st.error(
        "Nem sikerült kapcsolódni a szerverhez. " "Ellenőrizd, hogy fut-e a backend!"
    )
except Exception as e:
    st.error(f"Hiba: {str(e)}")
