# Backend Deployment - Railway

## Lépések

### 1. GitHub Push

```bash
cd backend
git add -A
git commit -m "Backend Railway deployment előkészítés"
git push
```

### 2. Railway Setup

1. Menj ide: https://railway.app
2. Bejelentkezés GitHub-bal
3. Kattints "New Project"-re
4. Válaszd: "Deploy from GitHub repo"
5. Válassz: `Viktor0703/Kutyasetaltatas` repository-t
6. Kattints "Deploy now"-ra

### 3. PostgreSQL Database hozzáadása

Railway-ben az app után:

1. Kattints a "+" gombra
2. Válaszd: "PostgreSQL"
3. A PostgreSQL automatikusan csatlakozik az alkalmazáshoz
4. Az alkalmazás automatikusan megkapja a `DATABASE_URL` environment variable-t

### 4. Build Command beállítása

Railway-ben az app settings-ben:

- **Start Command:** `uvicorn main:app --host 0.0.0.0 --port $PORT`
- **Root Directory:** `backend`

### 5. Az app indítása után

- Railway automatikusan ad egy publikus URL-t (pl: `https://your-app-name-production.up.railway.app`)
- Ez lesz a `API_URL` a frontend Streamlit Cloud secretsban

## Hibaelhárítás

### Database migration (ha már volt SQLite adat)

Ha van már adat az SQLite-ban és azt szeretnéd átvinni:

```bash
# Helyi SQLite dump export (ha szükséges)
# Ezt pedig manuálisan kell PostgreSQL-be importálni
```

### Connection issues

- Ellenőrizd, hogy az adatbázis URL helyes-e: Railway → PostgreSQL → Variables
- Nézd meg a logokat: Railway → Logs

## Environment Variables

Railway automatikusan beállítja:

- `DATABASE_URL` - PostgreSQL connection string
- `PORT` - Az alkalmazás port-ja

Az app ezt már olvassa a `database.py`-ből.
