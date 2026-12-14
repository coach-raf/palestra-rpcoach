from pathlib import Path
from email.utils import parsedate_to_datetime
import time
import urllib.request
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


def _calcola_offset_orario() -> float:
    try:
        req = urllib.request.Request("https://www.google.com", method="HEAD")
        with urllib.request.urlopen(req, timeout=3) as resp:
            date_hdr = resp.headers.get("Date")
            if date_hdr:
                server_ts = parsedate_to_datetime(date_hdr).timestamp()
                diff = server_ts - time.time()
                return diff if abs(diff) > 30 else 0.0
    except Exception:
        pass
    return 0.0


def _applica_patch_orario_oauth() -> None:
    offset = _calcola_offset_orario()
    if offset == 0.0:
        return
    try:
        import google.auth._helpers as _ga_helpers
        if not getattr(_ga_helpers, "_rp_time_patched", False):
            _orig_utcnow = _ga_helpers.utcnow
            import datetime as _dt
            _ga_helpers.utcnow = lambda: _orig_utcnow() + _dt.timedelta(seconds=offset)
            _ga_helpers._rp_time_patched = True
    except Exception:
        pass


def gsheets_attivo() -> bool:
    if "__gs_attivo_flag" in st.session_state:
        return st.session_state["__gs_attivo_flag"]
    try:
        res = "gcp_service_account" in st.secrets and bool(
            str(st.secrets.get("DRIVE_FOLDER_ID", "")).strip()
        )
    except Exception:
        res = False
    st.session_state["__gs_attivo_flag"] = res
    return res


@st.cache_resource(show_spinner=False)
def _client_gspread():
    import gspread
    from google.oauth2.service_account import Credentials

    _applica_patch_orario_oauth()
    scopes = [
        "https://www.googleapis.com/auth/spreadsheets",
        "https://www.googleapis.com/auth/drive",
    ]
    creds = Credentials.from_service_account_info(
        dict(st.secrets["gcp_service_account"]), scopes=scopes
    )
    return gspread.authorize(creds)


@st.cache_resource(show_spinner=False)
def _apri_foglio():
    gc = _client_gspread()
    if "GSHEET_ID" in st.secrets and str(st.secrets["GSHEET_ID"]).strip():
        return gc.open_by_key(str(st.secrets["GSHEET_ID"]).strip())
    return gc.open(GSHEET_TITLE)


def _worksheet_tab(tab_name: str, cols: list[str] | None = None, create_if_missing: bool = False):
    ws_cache = st.session_state.setdefault("__gs_ws_handles", {})
    if tab_name in ws_cache:
        return ws_cache[tab_name]

    sh = _apri_foglio()
    for ws in sh.worksheets():
        ws_cache[ws.title] = ws
    if tab_name in ws_cache:
        return ws_cache[tab_name]

    if not create_if_missing:
        raise RuntimeError(f"Scheda '{tab_name}' non trovata in {GSHEET_TITLE}")

    ws = sh.add_worksheet(
        title=tab_name,
        rows=max(200, (len(cols) if cols else 10) + 20),
        cols=max(20, (len(cols) if cols else 10) + 2),
    )
    if cols:
        ws.update("A1", [cols])
    ws_cache[tab_name] = ws
    return ws


@st.cache_data(ttl=120, show_spinner=False)
def _scarica_tab_remota(tab: str) -> pd.DataFrame:
    ws = _worksheet_tab(tab, create_if_missing=True)
    vals = ws.get_all_values()
    if not vals:
        return pd.DataFrame()
    headers = vals[0]
    body = [r + [""] * (len(headers) - len(r)) for r in vals[1:]]
    return pd.DataFrame(body, columns=headers)


def leggi_tabella(percorso: str) -> pd.DataFrame | None:
    nome_file = Path(str(percorso)).name
    if not gsheets_attivo() or nome_file not in GSHEET_TAB_MAP:
        return None
    tab = GSHEET_TAB_MAP[nome_file]
    key = f"__gs_cache_{tab}"
    if key in st.session_state:
        return st.session_state[key]
    try:
        df = _scarica_tab_remota(tab)
        st.session_state[key] = df
        return df
    except Exception as e:
        st.warning(f"Lettura Google Sheets ({tab}) non riuscita: {e}")
        return None


def salva_tabella(df: pd.DataFrame, percorso: str) -> None:
    if not gsheets_attivo():
        return
    nome_file = Path(str(percorso)).name
    if nome_file not in GSHEET_TAB_MAP:
        st.warning(f"File '{percorso}' non mappato in GSHEET_TAB_MAP.")
        return
    tab = GSHEET_TAB_MAP[nome_file]
    cols = [str(c) for c in df.columns]
    ws = _worksheet_tab(tab, cols=cols, create_if_missing=True)
    clean = df.copy().fillna("")
    for c in clean.columns:
        clean[c] = clean[c].apply(
            lambda v: v.isoformat() if hasattr(v, "isoformat") else str(v)
        )
    try:
        ws.clear()
        ws.update("A1", [cols] + clean.values.tolist())
        _scarica_tab_remota.clear()
        try:
            st.session_state[f"__gs_cache_{tab}"] = clean.copy()
            st.session_state.pop(f"__df_norm_{nome_file}", None)
        except Exception:
            pass
    except Exception as e:
        try:
            st.error(f"Salvataggio Google Sheets ({tab}) non riuscito: {e}")
        except Exception:
            print(f"[ERR] Salvataggio Google Sheets ({tab}) non riuscito: {e}")
