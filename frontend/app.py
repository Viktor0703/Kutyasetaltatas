import streamlit as st
import requests
import time
import os

# API URL - environment variable-ból vagy default localhost
API_URL = os.getenv("API_URL", "http://localhost:8000")

st.set_page_config(page_title="Dog Walking App", page_icon="🐕", layout="wide")

if "volunteer_id" not in st.session_state:
    st.session_state.volunteer_id = None
    st.session_state.volunteer_name = None

# Ha nincs bejelentkezve, bejelentkezési felület megjelenítése
if st.session_state.volunteer_id is None:
    st.title("🔑 Bejelentkezés")
    
    tab1, tab2 = st.tabs(["Bejelentkezés", "Regisztráció"])

    with tab1:
        col1, col2, col3 = st.columns([1, 2, 1])

        with col2:
            st.subheader("Önkéntes Bejelentkezés")

            try:
                volunteers_response = requests.get(f"{API_URL}/volunteers/")
                if volunteers_response.status_code == 200:
                    volunteers = volunteers_response.json()

                    if not volunteers:
                        st.warning(
                            "Nincs regisztrált önkéntes. "
                            "Regisztráld magad az alábbi szektióban!"
                        )
                    else:
                        volunteer_names = {v["id"]: v["name"] for v in volunteers}

                        selected_volunteer_id = st.selectbox(
                            "Válassz egy admint:",
                            options=list(volunteer_names.keys()),
                            format_func=lambda x: volunteer_names[x],
                            key="volunteer_select",
                        )

                        st.divider()

                        pin = st.text_input(
                            "5 számjegyes PIN:", max_chars=5, type="password", key="login_pin"
                        )

                        if st.button("Bejelentkezés", use_container_width=True, type="primary"):
                            if not pin or len(pin) != 5 or not pin.isdigit():
                                st.error("Kérjük adjon meg egy 5 számjegyes PIN-t!")
                            else:
                                try:
                                    response = requests.post(
                                        f"{API_URL}/volunteers/login", json={"pin": pin}
                                    )
                                    if response.status_code == 200:
                                        data = response.json()
                                        if data["id"] == selected_volunteer_id:
                                            st.session_state.volunteer_id = data["id"]
                                            st.session_state.volunteer_name = data["name"]
                                            st.success(f"Üdvözlünk, {data['name']}!")
                                            st.rerun()
                                        else:
                                            st.error("A PIN nem felel meg az kiválasztott adminnak!")
                                    else:
                                        st.error("Hibás PIN!")
                                except requests.exceptions.ConnectionError:
                                    st.error(
                                        "Nem sikerült kapcsolódni a szerverhez. "
                                        "Ellenőrizd, hogy fut-e a backend!"
                                    )
                                except Exception as e:
                                    st.error(f"Hiba: {str(e)}")
                else:
                    st.error("Hiba az adminok lekérésekor")
            except requests.exceptions.ConnectionError:
                st.error(
                    "Nem sikerült kapcsolódni a szerverhez. "
                    "Ellenőrizd, hogy fut-e a backend!"
                )
            except Exception as e:
                st.error(f"Hiba: {str(e)}")

    with tab2:
        col1, col2, col3 = st.columns([1, 2, 1])

        with col2:
            st.subheader("Új Önkéntes Regisztrálása")

            reg_name = st.text_input("Neved:", key="reg_name")

            reg_pin = st.text_input(
                "5 számjegyes PIN (jelszó):", max_chars=5, type="password", key="reg_pin"
            )

            reg_pin_confirm = st.text_input(
                "PIN megerősítése:", max_chars=5, type="password", key="reg_pin_confirm"
            )

            if st.button("Regisztráció", use_container_width=True, type="primary"):
                if not reg_name:
                    st.error("Kérjük add meg a neved!")
                elif not reg_pin or len(reg_pin) != 5:
                    st.error("Kérjük adj meg egy 5 számjegyes PIN-t!")
                elif not reg_pin.isdigit():
                    st.error("A PIN csak számjegyeket tartalmazhat!")
                elif reg_pin != reg_pin_confirm:
                    st.error("A PIN-ek nem egyeznek!")
                else:
                    try:
                        response = requests.post(
                            f"{API_URL}/volunteers/register",
                            json={"name": reg_name, "pin": reg_pin},
                        )
                        if response.status_code == 200:
                            st.success(
                                f"✅ Sikeresen regisztráltál! "
                                f"Mostantól bejelentkezhetsz a PIN-ed segítségével."
                            )
                        elif response.status_code == 400:
                            st.error("Ez a PIN már foglalt! Válassz egy másik PIN-t.")
                        else:
                            st.error("Hiba a regisztráció során")
                    except requests.exceptions.ConnectionError:
                        st.error(
                            "Nem sikerült kapcsolódni a szerverhez. "
                            "Ellenőrizd, hogy fut-e a backend!"
                        )
                    except Exception as e:
                        st.error(f"Hiba: {str(e)}")

# Bejelentkezve - a teljes app megjelenítése
else:
    col1, col2 = st.columns([4, 1])
    with col1:
        st.title("🐕 Kutyasétáltatás Kezelő")
        st.write(f"Bejelentkezve: **{st.session_state.volunteer_name}**")
    with col2:
        if st.button("Kijelentkezés"):
            st.session_state.volunteer_id = None
            st.session_state.volunteer_name = None
            st.rerun()

    st.divider()

    pages = [
        st.Page("pages/dashboard.py", title="📊 Irányítópult"),
        st.Page("pages/start_walk.py", title="▶️ Séta Indítása"),
        st.Page("pages/end_walk.py", title="⏹️ Séta Befejezése"),
        # st.Page("pages/daily_stats.py", title="📈 Napi Statisztika"),
        st.Page("pages/admin.py", title="⚙️ Admin"),
    ]

    pg = st.navigation(pages)
    pg.run()

# cd frontend
# pip install -r requirements.txt
# streamlit run app.py
