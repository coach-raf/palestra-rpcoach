import pandas as pd
import streamlit as st

GSHEET_TITLE = "RP_Coach_DB"
GSHEET_TAB_MAP = {
    "utenti.csv": "utenti",
    "carichi_atleti.csv": "carichi_atleti",
    "diario_sessioni.csv": "diario_sessioni",
    "profilo_benessere.csv": "profilo_benessere",
    "scheda_atleti.csv": "scheda_atleti",
    "macros_atleti.csv": "macros_atleti",
    "chat_privata.csv": "chat_privata",
}


def gsheets_attivo() -> bool:
    try:
        return "gcp_service_account" in st.secrets and bool(
            str(st.secrets.get("DRIVE_FOLDER_ID", "")).strip()
        )
    except Exception:
        return False


@st.cache_resource(show_spinner=False)
def _client_gspread():
    import gspread
    from google.oauth2.service_account import Credentials

    scopes = [
        "https://www.googleapis.com/auth/spreadsheets",
        "https://www.googleapis.com/auth/drive",
    ]
    creds = Credentials.from_service_account_info(
        dict(st.secrets["gcp_service_account"]), scopes=scopes
    )
    return gspread.authorize(creds)


@st.cache_resource(show_spinner=False)
def _apri_o_crea_foglio():
    gc = _client_gspread()
    folder_id = str(st.secrets["DRIVE_FOLDER_ID"]).strip()
    try:
        return gc.open(GSHEET_TITLE)
    except Exception:
        return gc.create(GSHEET_TITLE, folder_id=folder_id)


def _worksheet_tab(tab_name: str, cols: list[str] | None = None):
    sh = _apri_o_crea_foglio()
    try:
        ws = sh.worksheet(tab_name)
    except Exception:
        ws = sh.add_worksheet(
            title=tab_name,
            rows=max(200, (len(cols) if cols else 10) + 20),
            cols=max(20, (len(cols) if cols else 10) + 2),
        )
        if cols:
            ws.update("A1", [cols])
    if len(sh.worksheets()) > 1:
        for w in sh.worksheets():
            if w.title == "Sheet1" and not w.get_all_values():
                try:
                    sh.del_worksheet(w)
                except Exception:
                    pass
    return ws


def leggi_tabella(percorso: str) -> pd.DataFrame | None:
    if not gsheets_attivo() or percorso not in GSHEET_TAB_MAP:
        return None
    tab = GSHEET_TAB_MAP[percorso]
    key = f"__gs_cache_{tab}"
    if key in st.session_state:
        return st.session_state[key].copy()
    try:
        vals = _worksheet_tab(tab).get_all_values()
        if not vals:
            df = pd.DataFrame()
        else:
            headers = vals[0]
            body = [r + [""] * (len(headers) - len(r)) for r in vals[1:]]
            df = pd.DataFrame(body, columns=headers)
        st.session_state[key] = df.copy()
        return df
    except Exception as e:
        st.warning(f"Lettura Google Sheets ({tab}) non riuscita: {e}")
        return None


def salva_tabella(df: pd.DataFrame, percorso: str) -> None:
    if not gsheets_attivo() or percorso not in GSHEET_TAB_MAP:
        return
    tab = GSHEET_TAB_MAP[percorso]
    cols = [str(c) for c in df.columns]
    ws = _worksheet_tab(tab, cols=cols)
    clean = df.copy().fillna("")
    for c in clean.columns:
        clean[c] = clean[c].apply(
            lambda v: v.isoformat() if hasattr(v, "isoformat") else str(v)
        )
    ws.clear()
    ws.update("A1", [cols] + clean.values.tolist())
    st.session_state[f"__gs_cache_{tab}"] = clean.copy()
