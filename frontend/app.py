import streamlit as st

API_URL = "http://localhost:8000"

st.set_page_config(page_title="Dog Walking App", page_icon="🐕", layout="wide")

if "volunteer_id" not in st.session_state:
    st.session_state.volunteer_id = None
    st.session_state.volunteer_name = None

if st.session_state.volunteer_id is None:
    st.switch_page("pages/login.py")
else:
    col1, col2 = st.columns([4, 1])
    with col1:
        st.title("🐕 Kutyasétáltatás Kezelő")
        st.write(f"Bejelentkezve: **{st.session_state.volunteer_name}**")
    with col2:
        if st.button("Kijelentkezés"):
            st.session_state.volunteer_id = None
            st.session_state.volunteer_name = None
            st.switch_page("pages/login.py")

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
