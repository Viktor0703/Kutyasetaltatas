# Deployment - Streamlit Cloud

## Lépések

### 1. GitHub Push

```bash
git add -A
git commit -m "Frontend deployment kész"
git push
```

### 2. Streamlit Cloud Setup

1. Menj ide: https://share.streamlit.io/
2. Bejelentkezés GitHub-bal
3. Kattints "New app"-ra
4. Válaszd ki a repository-t: `Viktor0703/Kutyasetaltatas`
5. **Branch:** main
6. **File path:** `frontend/app.py`
7. Deploy gombra kattints

### 3. Streamlit Cloud Secrets (Environment Variables)

Az app deploy után:

1. Kattints az app alján lévő "..." menüre
2. Válaszd: "Edit secrets"
3. Add hozzá:

```
API_URL = https://your-backend-url.railway.app
```

## Telepítés után

- Az app elérhető lesz: `https://share.streamlit.io/your-app-name`
- Mobilról is elérhető lesz
- Automatikusan frissül, ha push-olsz a GitHub-ra

## Hibaelhárítás

Ha az app nem csatlakozik a backendhez:

- Ellenőrizd, hogy a backend URL helyes-e a secretsban
- Nézd meg a naplókat: "Manage app" → "Logs"
