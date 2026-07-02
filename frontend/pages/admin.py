import streamlit as st
import requests
from datetime import datetime, date

API_URL = "http://localhost:8000"

st.set_page_config(page_title="Admin", page_icon="⚙️")

if not st.session_state.get("volunteer_id"):
    st.error("Kérjük jelentkezz be!")
    st.stop()

st.title("⚙️ Admin Terület")

tab1, tab2, tab3, tab4, tab5 = st.tabs(
    [
        "Új Kutya",
        "Kutyák Szerkesztése",
        "Új Sétáltató",
        "Sétáltatók Szerkesztése",
        "Önkéntesek",
    ]
)

with tab1:
    st.subheader("Új Kutya Hozzáadása")

    col1, col2 = st.columns(2)
    with col1:
        dog_name = st.text_input("Kutya neve:")
        dog_breed = st.text_input("Fajta:")
        dog_kennel = st.text_input("Kennel szám:")

    with col2:
        dog_birth_date = st.date_input(
            "Születési ideje:",
            min_value=date(2010, 1, 1)
        )
        dog_important = st.text_area("Fontos információk (opcionális):")

    if st.button("Kutya Hozzáadása", use_container_width=True, type="primary"):
        if not dog_name or not dog_breed or not dog_kennel:
            st.error("Kérjük tölts ki minden kötelező mezőt!")
        else:
            try:
                response = requests.post(
                    f"{API_URL}/dogs/",
                    json={
                        "name": dog_name,
                        "breed": dog_breed,
                        "kennel_number": dog_kennel,
                        "birth_date": (dog_birth_date.isoformat()),
                        "important_info": (dog_important if dog_important else None),
                    },
                )
                if response.status_code == 200:
                    st.success(f"✅ Kutya hozzáadva: {dog_name}")
                    st.rerun()
                else:
                    st.error("Hiba a kutya hozzáadásakor")
            except Exception as e:
                st.error(f"Hiba: {str(e)}")

with tab2:
    st.subheader("Kutyák Szerkesztése")

    try:
        dogs_response = requests.get(f"{API_URL}/dogs/")
        if dogs_response.status_code == 200:
            dogs = dogs_response.json()

            if not dogs:
                st.info("Nincs kutya az adatbázisban")
            else:
                dog_names = {d["id"]: d["name"] for d in dogs}
                selected_dog_id = st.selectbox(
                    "Válassz egy kutyát szerkesztéshez:",
                    options=list(dog_names.keys()),
                    format_func=lambda x: dog_names[x],
                    key="edit_dog_select",
                )

                if selected_dog_id:
                    selected_dog = next(
                        (d for d in dogs if d["id"] == selected_dog_id), None
                    )

                    if selected_dog:
                        st.divider()
                        st.subheader(f"📝 Szerkesztés: {selected_dog['name']}")

                        with st.form(f"edit_dog_form_{selected_dog_id}"):
                            col1, col2 = st.columns(2)

                            with col1:
                                edit_dog_name = st.text_input(
                                    "Kutya neve:", value=(selected_dog["name"])
                                )
                                edit_dog_breed = st.text_input(
                                    "Fajta:", value=(selected_dog["breed"])
                                )
                                edit_dog_kennel = st.text_input(
                                    "Kennel szám:",
                                    value=(selected_dog["kennel_number"]),
                                )

                            with col2:
                                birth_date_str = selected_dog["birth_date"]
                                if "T" in birth_date_str:
                                    birth_date_str = birth_date_str.split("T")[0]
                                birth_date_obj = datetime.fromisoformat(
                                    birth_date_str
                                ).date()
                                edit_dog_birth_date = st.date_input(
                                    "Születési ideje:",
                                    value=(birth_date_obj),
                                    min_value=date(2010, 1, 1)
                                )
                                edit_dog_important = st.text_area(
                                    "Fontos információk:",
                                    value=(selected_dog["important_info"] or ""),
                                    height=100,
                                )

                            st.divider()

                            col1, col2, col3 = st.columns(3)

                            with col1:
                                submit_button = st.form_submit_button(
                                    "💾 Mentés", use_container_width=True
                                )

                            with col2:
                                st.form_submit_button(
                                    "🔄 Mégse", use_container_width=True
                                )

                            with col3:
                                pass

                            if submit_button:
                                if (
                                    not edit_dog_name
                                    or not edit_dog_breed
                                    or not edit_dog_kennel
                                ):
                                    st.error(
                                        "Kérjük tölts ki " "minden kötelező mezőt!"
                                    )
                                else:
                                    try:
                                        response = requests.put(
                                            f"{API_URL}/dogs/" f"{selected_dog_id}",
                                            json={
                                                "name": (edit_dog_name),
                                                "breed": (edit_dog_breed),
                                                "kennel_number": (edit_dog_kennel),
                                                "birth_date": (
                                                    edit_dog_birth_date.isoformat()
                                                ),
                                                "important_info": (
                                                    edit_dog_important
                                                    if edit_dog_important
                                                    else None
                                                ),
                                            },
                                        )
                                        if response.status_code == 200:
                                            st.success("✅ Kutya adatai " "frissítve!")
                                            st.rerun()
                                        else:
                                            st.error("Hiba a " "frissítéskor")
                                    except Exception as e:
                                        st.error(f"Hiba: {str(e)}")

                        st.divider()

                        col1, col2, col3, col4 = st.columns(4)

                        with col1:
                            st.metric("Séták száma", selected_dog["walks_count"])

                        with col2:
                            total_hours = round(
                                selected_dog["total_duration_minutes"] / 60, 2
                            )
                            st.metric("Összes sétaidő", f"{total_hours} óra")

                        with col3:
                            pass

                        with col4:
                            if st.button(
                                "🗑️ Kutya Törlése",
                                use_container_width=True,
                                type="secondary",
                            ):
                                try:
                                    response = requests.delete(
                                        f"{API_URL}/dogs/" f"{selected_dog_id}"
                                    )
                                    if response.status_code == 200:
                                        st.success("✅ Kutya törölve!")
                                        st.rerun()
                                    else:
                                        st.error("Hiba a törléskor")
                                except Exception as e:
                                    st.error(f"Hiba: {str(e)}")

        else:
            st.error("Hiba a kutyák lekérésekor")
    except requests.exceptions.ConnectionError:
        st.error(
            "Nem sikerült kapcsolódni a szerverhez. "
            "Ellenőrizd, hogy fut-e a backend!"
        )
    except Exception as e:
        st.error(f"Hiba: {str(e)}")

with tab3:
    st.subheader("Új Sétáltató Hozzáadása")

    walker_name = st.text_input("Sétáltató neve:")
    walker_phone = st.text_input("Telefonszám:")
    walker_id_number = st.text_input("Személyi igazolvány száma:")

    if st.button("➕ Sétáltató Hozzáadása", use_container_width=True, type="primary"):
        if not walker_name or not walker_phone or not walker_id_number:
            st.error("Kérjük tölts ki minden mezőt!")
        else:
            try:
                response = requests.post(
                    f"{API_URL}/walkers/",
                    json={
                        "name": walker_name,
                        "phone": walker_phone,
                        "id_number": walker_id_number,
                    },
                )
                if response.status_code == 200:
                    st.success(f"✅ Sétáltató hozzáadva: " f"{walker_name}")
                    st.rerun()
                elif response.status_code == 400:
                    st.error("Ez a személyi igazolvány " "szám már létezik!")
                else:
                    st.error("Hiba a sétáltató " "hozzáadásakor")
            except Exception as e:
                st.error(f"Hiba: {str(e)}")

with tab4:
    st.subheader("Sétáltatók Szerkesztése")

    try:
        walkers_response = requests.get(f"{API_URL}/walkers/")
        if walkers_response.status_code == 200:
            walkers = walkers_response.json()

            if not walkers:
                st.info("Nincs sétáltató az adatbázisban")
            else:
                walker_names = {w["id"]: w["name"] for w in walkers}
                selected_walker_id = st.selectbox(
                    "Válassz egy sétáltatót:",
                    options=list(walker_names.keys()),
                    format_func=lambda x: (walker_names[x]),
                    key="edit_walker_select",
                )

                if selected_walker_id:
                    selected_walker = next(
                        (w for w in walkers if w["id"] == selected_walker_id), None
                    )

                    if selected_walker:
                        st.divider()
                        st.subheader(f"📝 Szerkesztés: " f"{selected_walker['name']}")

                        with st.form(f"edit_walker_form_" f"{selected_walker_id}"):
                            edit_walker_name = st.text_input(
                                "Sétáltató neve:", value=(selected_walker["name"])
                            )
                            edit_walker_phone = st.text_input(
                                "Telefonszám:", value=(selected_walker["phone"])
                            )
                            edit_walker_id = st.text_input(
                                "Személyi igazolvány " "száma:",
                                value=(selected_walker["id_number"]),
                            )

                            st.divider()

                            col1, col2, col3 = st.columns(3)

                            with col1:
                                submit_button = st.form_submit_button(
                                    "💾 Mentés", use_container_width=True
                                )

                            with col2:
                                st.form_submit_button(
                                    "🔄 Mégse", use_container_width=True
                                )

                            with col3:
                                pass

                            if submit_button:
                                if (
                                    not edit_walker_name
                                    or not edit_walker_phone
                                    or not edit_walker_id
                                ):
                                    st.error("Kérjük tölts ki " "minden mezőt!")
                                else:
                                    try:
                                        response = requests.put(
                                            f"{API_URL}/"
                                            f"walkers/"
                                            f"{selected_walker_id}",
                                            json={
                                                "name": (edit_walker_name),
                                                "phone": (edit_walker_phone),
                                                "id_number": (edit_walker_id),
                                            },
                                        )
                                        if response.status_code == 200:
                                            st.success(
                                                "✅ "
                                                "Sétáltató "
                                                "adatai "
                                                "frissítve!"
                                            )
                                            st.rerun()
                                        elif response.status_code == 400:
                                            st.error(
                                                "Ez a "
                                                "személyi "
                                                "igazolvány "
                                                "szám már "
                                                "létezik!"
                                            )
                                        else:
                                            st.error("Hiba a " "frissítéskor")
                                    except Exception as e:
                                        st.error(f"Hiba: " f"{str(e)}")

                        st.divider()

                        if st.button(
                            "🗑️ Sétáltató Törlése",
                            use_container_width=True,
                            type="secondary",
                        ):
                            try:
                                response = requests.delete(
                                    f"{API_URL}/" f"walkers/" f"{selected_walker_id}"
                                )
                                if response.status_code == 200:
                                    st.success("✅ Sétáltató " "törölve!")
                                    st.rerun()
                                else:
                                    st.error("Hiba a törléskor")
                            except Exception as e:
                                st.error(f"Hiba: {str(e)}")

        else:
            st.error("Hiba a sétáltatók " "lekérésekor")
    except requests.exceptions.ConnectionError:
        st.error(
            "Nem sikerült kapcsolódni "
            "a szerverhez. "
            "Ellenőrizd, hogy fut-e a backend!"
        )
    except Exception as e:
        st.error(f"Hiba: {str(e)}")

with tab5:
    st.subheader("Új Önkéntes Regisztrálása")

    col1, col2 = st.columns(2)
    with col1:
        volunteer_name = st.text_input("Önkéntes neve:")
    with col2:
        volunteer_pin = st.text_input("5 számjegyes PIN:", max_chars=5, type="password")

    if st.button("Önkéntes Regisztrálása", use_container_width=True, type="primary"):
        if not volunteer_name:
            st.error("Kérjük add meg az önkéntes nevét!")
        elif not volunteer_pin or len(volunteer_pin) != 5:
            st.error("Kérjük adj meg egy 5 számjegyes PIN-t!")
        elif not volunteer_pin.isdigit():
            st.error("A PIN csak számjegyeket tartalmazhat!")
        else:
            try:
                response = requests.post(
                    f"{API_URL}/volunteers/register",
                    json={"name": volunteer_name, "pin": volunteer_pin},
                )
                if response.status_code == 200:
                    st.success(f"✅ Önkéntes regisztrálva: " f"{volunteer_name}")
                    st.rerun()
                elif response.status_code == 400:
                    st.error("Ez a PIN már foglalt! " "Válassz egy másik PIN-t.")
                else:
                    st.error("Hiba az önkéntes " "regisztrálásakor")
            except Exception as e:
                st.error(f"Hiba: {str(e)}")

    st.divider()
    st.subheader("Regisztrált Önkéntesek")

    try:
        volunteers_response = requests.get(f"{API_URL}/volunteers/")
        if volunteers_response.status_code == 200:
            volunteers = volunteers_response.json()
            if volunteers:
                for vol in volunteers:
                    st.text(f"👤 {vol['name']} (ID: {vol['id']})")
            else:
                st.info("Nincs regisztrált önkéntes")
    except Exception as e:
        st.error(f"Hiba: {str(e)}")
