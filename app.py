import base64
import datetime
import hashlib
import os
import pandas as pd
from PIL import Image
import streamlit as st

FILE_UTENTI = "utenti.csv"
FILE_DATI = "carichi_atleti.csv"
FILE_DIARIO = "diario_sessioni.csv"
FILE_PROFILO = "profilo_benessere.csv"
FILE_SCHEDA = "scheda_atleti.csv"

LOGO_FILES = ["logo_rp.jpg", "logo_rp.png", "logo_rp.jpeg", "unnamed.jpg"]

COLONNE_UTENTI = ["Username", "PinHash", "Stato", "Scadenza", "GiorniSettimana"]

COLONNE_DATI = [
    "Atleta",
    "Settimana",
    "Sessione",
    "Esercizio",
    "N_Serie",
    "Peso (kg)",
    "Serie",
    "Ripetizioni",
    "RPE / RIR",
    "1RM Stimato (kg)",
    "Data",
    "Note",
]

COLONNE_DIARIO = [
    "Atleta",
    "Settimana",
    "Data",
    "Sessione",
    "Voto Allenamento",
    "Fatica",
    "Stress",
    "Sonno",
    "Note Coach",
]

COLONNE_PROFILO = [
    "Atleta",
    "Data",
    "Settimana",
    "Peso Corporeo (kg)",
    "Altezza (cm)",
    "Fame (1-10)",
    "Problemi Digestivi",
    "Dettagli Digestione / Alimentazione",
]

COLONNE_SCHEDA = [
    "Atleta",
    "Sessione",
    "Ordine",
    "Esercizio",
    "Serie Target",
    "Ripetizioni Target",
    "RPE / Recupero",
    "Note Scheda",
]

COACH_USERS = {"coach", "admin", "coachrp"}

LISTA_ESERCIZI_ESTESA = [
    # --- PETTO ---
    "Panca Piana con Bilanciere",
    "Panca Inclinata con Bilanciere",
    "Panca Declinata con Bilanciere",
    "Panca Piana con Manubri",
    "Panca Inclinata con Manubri",
    "Panca Inclinata con Manubri (30°/45°)",
    "Croci ai Cavi",
    "Croci ai Cavi Alti",
    "Croci ai Cavi Bassi",
    "Croci con Manubri",
    "Chest Press",
    "Pectoral Machine",
    "Dip alle Parallele (Petto)",
    "Piegamenti sulle Braccia (Push-up)",
    "Push-up con Zavorra",
    # --- DORSO ---
    "Trazioni alla Sbarra (Pull-up)",
    "Trazioni Zavorrate",
    "Lat Machine Avanti",
    "Lat Machine Presa Inversa",
    "Lat Machine Presa Neutra",
    "Rematore con Bilanciere",
    "Pendlay Row",
    "Rematore con Manubrio",
    "Rematore su Panca (Chest-Supported Row)",
    "Pulley Basso",
    "T-Bar Row",
    "Pulldown a Braccia Tese",
    "Chin-up",
    # --- GAMBE ---
    "Squat con Bilanciere",
    "Low Bar Squat",
    "High Bar Squat",
    "Front Squat",
    "Goblet Squat",
    "Leg Press 45°",
    "Hack Squat",
    "Pendulum Squat",
    "Affondi con Manubri",
    "Affondi in Camminata",
    "Bulgarian Split Squat",
    "Stacco da Terra (Conventional)",
    "Trap Bar Deadlift",
    "Stacco Sumo",
    "Stacco Romeno (RDL)",
    "Stacco Romeno con Manubri",
    "Leg Extension",
    "Leg Curl Sdraiato",
    "Leg Curl Seduto",
    "Hip Thrust",
    "Glute Bridge",
    "Calf Raise in Piedi",
    "Calf Raise Seduto",
    "Calf Raise alla Leg Press",
    # --- SPALLE ---
    "Military Press (Lento Avanti)",
    "Lento con Manubri da Seduto",
    "Lento con Manubri in Piedi",
    "Arnold Press",
    "Alzate Laterali con Manubri",
    "Alzate Laterali ai Cavi",
    "Alzate Laterali su Panca Inclinata",
    "Alzate Laterali 90° (Posteriori)",
    "Face Pull",
    "Alzate Frontali",
    "Scrollate (Shrugs)",
    # --- BRACCIA ---
    "Drag Curl",
    "Curl con Bilanciere",
    "Curl con Bilanciere EZ",
    "Curl con Manubri su Panca Inclinata",
    "Curl a Martello (Hammer Curl)",
    "Curl ai Cavi",
    "Curl Concentrato",
    "Preacher Curl (Scott Curl)",
    "Spider Curl",
    "Panca Piana Presa Stretta",
    "French Press con Bilanciere EZ",
    "Skullcrusher con Manubri",
    "Pushdown ai Cavi per Tricipiti",
    "Pushdown con Corda ai Cavi",
    "Estensioni Tricipiti Sopra la Testa",
    "Kickback Tricipiti",
    "Dip alle Parallele (Tricipiti)",
    # --- CORE ---
    "Crunch Addominali",
    "Crunch ai Cavi",
    "Plank",
    "Side Plank",
    "Leg Raise alla Sbarra",
    "Hanging Leg Raise",
    "Ab Wheel Rollout",
    "Russian Twist",
    # --- ALTRO ---
    "Altro (scrivi tu...)",
]

logo_path = next((f for f in LOGO_FILES if os.path.exists(f)), None)
page_icon_val = Image.open(logo_path) if logo_path else "🐺"

st.set_page_config(
    page_title="RP Coaching - Performance & Coaching",
    page_icon=page_icon_val,
    layout="centered",
)


def logo_data_uri(path: str | None) -> str | None:
    if not path or not os.path.exists(path):
        return None
    ext = os.path.splitext(path)[1].lower().lstrip(".")
    mime = "image/png" if ext == "png" else "image/jpeg"
    with open(path, "rb") as f:
        encoded = base64.b64encode(f.read()).decode("utf-8")
    return f"data:{mime};base64,{encoded}"


logo_uri = logo_data_uri(logo_path)
logo_html = (
    f'<img src="{logo_uri}" alt="RP Coaching Logo" '
    f'style="width:68px;height:68px;object-fit:cover;border-radius:14px;'
    f'border:1px solid rgba(225, 29, 72, 0.45);box-shadow:0 4px 14px rgba(0,0,0,0.35);" />'
    if logo_uri
    else '<div style="font-size:2.2rem;line-height:1;">🐺</div>'
)

st.markdown(
    """
    <style>
        .block-container {
            padding-top: 1.8rem;
            padding-bottom: 3rem;
            max-width: 880px;
        }
        .rp-hero {
            background: linear-gradient(135deg, #111318 0%, #1e222b 60%, #2a1820 100%);
            border: 1px solid rgba(255, 255, 255, 0.09);
            border-left: 5px solid #e11d48;
            border-radius: 16px;
            padding: 20px 22px;
            margin-bottom: 20px;
            box-shadow: 0 8px 24px rgba(0, 0, 0, 0.22);
            display: flex;
            align-items: center;
            gap: 16px;
        }
        .rp-hero-badge {
            display: inline-block;
            font-size: 0.74rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            color: #fb7185;
            background: rgba(225, 29, 72, 0.14);
            border: 1px solid rgba(225, 29, 72, 0.35);
            padding: 3px 10px;
            border-radius: 999px;
            margin-bottom: 8px;
        }
        .rp-hero-title {
            font-size: 1.65rem;
            font-weight: 800;
            margin: 0;
            letter-spacing: -0.02em;
        }
        .rp-hero-sub {
            font-size: 0.93rem;
            opacity: 0.82;
            margin: 6px 0 0 0;
        }
        .rp-card {
            background: rgba(255, 255, 255, 0.025);
            border: 1px solid rgba(255, 255, 255, 0.09);
            border-left: 3px solid #e11d48;
            border-radius: 12px;
            padding: 14px 16px;
            margin: 10px 0 14px 0;
        }
        .rp-card-soft {
            background: rgba(255, 255, 255, 0.02);
            border: 1px solid rgba(255, 255, 255, 0.08);
            border-radius: 12px;
            padding: 14px 16px;
            margin: 10px 0 14px 0;
        }
        div[data-testid="stMetric"] {
            background: rgba(255, 255, 255, 0.03);
            border: 1px solid rgba(255, 255, 255, 0.08);
            border-radius: 12px;
            padding: 12px 14px;
        }
        .stButton > button, .stDownloadButton > button {
            border-radius: 10px;
            font-weight: 600;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


def hash_pin(pin: str) -> str:
    return hashlib.sha256(pin.encode("utf-8")).hexdigest()


def calcola_1rm(peso, reps) -> float:
    p = pd.to_numeric(peso, errors="coerce")
    r = pd.to_numeric(reps, errors="coerce")
    if pd.isna(p) or pd.isna(r) or p <= 0 or r <= 0:
        return 0.0
    if r == 1:
        return round(float(p), 1)
    return round(float(p * (1.0 + r / 30.0)), 1)


def opzioni_sessioni_da_giorni(giorni_sett: int) -> list[str]:
    g = max(1, min(7, int(giorni_sett)))
    nomi_default = {
        1: ["Giorno 1 - Full Body"],
        2: ["Giorno 1 - Upper Body", "Giorno 2 - Lower Body"],
        3: ["Giorno 1 - Push", "Giorno 2 - Pull", "Giorno 3 - Legs"],
        4: [
            "Giorno 1 - Upper A",
            "Giorno 2 - Lower A",
            "Giorno 3 - Upper B",
            "Giorno 4 - Lower B",
        ],
        5: [
            "Giorno 1 - Upper A",
            "Giorno 2 - Lower A",
            "Giorno 3 - Push",
            "Giorno 4 - Pull",
            "Giorno 5 - Legs",
        ],
        6: [
            "Giorno 1 - Push A",
            "Giorno 2 - Pull A",
            "Giorno 3 - Legs A",
            "Giorno 4 - Push B",
            "Giorno 5 - Pull B",
            "Giorno 6 - Legs B",
        ],
        7: [
            "Giorno 1 - Sessione 1",
            "Giorno 2 - Sessione 2",
            "Giorno 3 - Sessione 3",
            "Giorno 4 - Sessione 4",
            "Giorno 5 - Sessione 5",
            "Giorno 6 - Sessione 6",
            "Giorno 7 - Sessione 7",
        ],
    }
    base = nomi_default.get(
        g, [f"Giorno {i} - Sessione {i}" for i in range(1, g + 1)]
    )
    return base + ["Sessione Personalizzata..."]


def calcola_settimana_atleta(
    data_str: str,
    giorni_sett: int,
    date_riferimento: list[str] | None = None,
) -> str:
    g = max(1, min(7, int(giorni_sett)))
    try:
        dt = datetime.date.fromisoformat(str(data_str).strip()[:10])
    except Exception:
        dt = datetime.date.today()

    date_valide = []
    if date_riferimento:
        for d in date_riferimento:
            try:
                date_valide.append(datetime.date.fromisoformat(str(d).strip()[:10]))
            except Exception:
                pass

    inizio = min(date_valide) if date_valide else dt
    giorni_trascorsi = (dt - inizio).days
    if giorni_trascorsi < 0:
        return "Settimana 1"

    span_giorni = max(7, g)
    num_settimana = (giorni_trascorsi // span_giorni) + 1
    return f"Settimana {num_settimana}"


def carica_utenti() -> pd.DataFrame:
    if os.path.exists(FILE_UTENTI):
        df = pd.read_csv(FILE_UTENTI, dtype=str).fillna("")
    else:
        df = pd.DataFrame(columns=COLONNE_UTENTI)

    for col in COLONNE_UTENTI:
        if col not in df.columns:
            if col == "Stato":
                df[col] = "Attivo"
            elif col == "GiorniSettimana":
                df[col] = "4"
            else:
                df[col] = ""

    df["Username"] = df["Username"].astype(str).str.strip().str.lower()
    df["PinHash"] = df["PinHash"].astype(str).str.strip()
    df["Stato"] = df["Stato"].astype(str).str.strip()
    df.loc[df["Stato"] == "", "Stato"] = "Attivo"
    df["Scadenza"] = df["Scadenza"].astype(str).str.strip()
    df["GiorniSettimana"] = (
        pd.to_numeric(df["GiorniSettimana"], errors="coerce")
        .fillna(4)
        .clip(1, 7)
        .astype(int)
        .astype(str)
    )

    return df[COLONNE_UTENTI]


def carica_dati_carichi() -> pd.DataFrame:
    if os.path.exists(FILE_DATI):
        df = pd.read_csv(FILE_DATI)
    else:
        df = pd.DataFrame(columns=COLONNE_DATI)

    for col in COLONNE_DATI:
        if col not in df.columns:
            if col == "Sessione":
                df[col] = df["Split"] if "Split" in df.columns else "Sessione 1"
            elif col == "Settimana":
                df[col] = "Settimana 1"
            elif col == "N_Serie":
                df[col] = 1
            elif col in ["Peso (kg)", "1RM Stimato (kg)"]:
                df[col] = 0.0
            elif col in ["Serie", "Ripetizioni"]:
                df[col] = 1
            else:
                df[col] = ""

    df["Atleta"] = df["Atleta"].fillna("").astype(str).str.strip().str.lower()
    df["Data"] = df["Data"].fillna("").astype(str).str.strip()
    df["Sessione"] = df["Sessione"].fillna("Sessione 1").astype(str).str.strip()
    df.loc[df["Sessione"] == "", "Sessione"] = "Sessione 1"
    df["Settimana"] = df["Settimana"].fillna("").astype(str).str.strip()
    df["Esercizio"] = df["Esercizio"].fillna("").astype(str).str.strip()
    df["RPE / RIR"] = df["RPE / RIR"].fillna("").astype(str)
    df["Note"] = df["Note"].fillna("").astype(str)

    df["N_Serie"] = pd.to_numeric(df["N_Serie"], errors="coerce").fillna(1).astype(int)
    df["Peso (kg)"] = pd.to_numeric(df["Peso (kg)"], errors="coerce").fillna(0.0)
    df["Serie"] = pd.to_numeric(df["Serie"], errors="coerce").fillna(1).astype(int)
    df["Ripetizioni"] = (
        pd.to_numeric(df["Ripetizioni"], errors="coerce").fillna(0).astype(int)
    )

    rm_esistente = pd.to_numeric(df["1RM Stimato (kg)"], errors="coerce")
    rm_calcolato = [
        calcola_1rm(p, r) for p, r in zip(df["Peso (kg)"], df["Ripetizioni"])
    ]
    df["1RM Stimato (kg)"] = (
        rm_esistente.fillna(pd.Series(rm_calcolato, index=df.index)).round(1)
    )

    return df[COLONNE_DATI]


def carica_diario() -> pd.DataFrame:
    if os.path.exists(FILE_DIARIO):
        df = pd.read_csv(FILE_DIARIO)
    else:
        df = pd.DataFrame(columns=COLONNE_DIARIO)

    for col in COLONNE_DIARIO:
        if col not in df.columns:
            if col == "Sessione":
                df[col] = df["Split"] if "Split" in df.columns else "Sessione 1"
            elif col == "Settimana":
                df[col] = "Settimana 1"
            elif col in ["Voto Allenamento", "Fatica", "Stress", "Sonno"]:
                df[col] = 0
            else:
                df[col] = ""

    df["Atleta"] = df["Atleta"].fillna("").astype(str).str.strip().str.lower()
    df["Data"] = df["Data"].fillna("").astype(str).str.strip()
    df["Settimana"] = df["Settimana"].fillna("Settimana 1").astype(str).str.strip()
    df.loc[df["Settimana"] == "", "Settimana"] = "Settimana 1"
    df["Sessione"] = df["Sessione"].fillna("Sessione 1").astype(str).str.strip()
    df.loc[df["Sessione"] == "", "Sessione"] = "Sessione 1"
    for num_col in ["Voto Allenamento", "Fatica", "Stress", "Sonno"]:
        df[num_col] = pd.to_numeric(df[num_col], errors="coerce").fillna(0).astype(int)
    df["Note Coach"] = df["Note Coach"].fillna("").astype(str)

    return df[COLONNE_DIARIO]


def carica_profilo() -> pd.DataFrame:
    if os.path.exists(FILE_PROFILO):
        df = pd.read_csv(FILE_PROFILO)
    else:
        df = pd.DataFrame(columns=COLONNE_PROFILO)

    for col in COLONNE_PROFILO:
        if col not in df.columns:
            if col in ["Peso Corporeo (kg)"]:
                df[col] = 0.0
            elif col in ["Altezza (cm)", "Fame (1-10)"]:
                df[col] = 0
            else:
                df[col] = ""

    df["Atleta"] = df["Atleta"].fillna("").astype(str).str.strip().str.lower()
    df["Data"] = df["Data"].fillna("").astype(str).str.strip()
    df["Settimana"] = df["Settimana"].fillna("Settimana 1").astype(str).str.strip()
    df.loc[df["Settimana"] == "", "Settimana"] = "Settimana 1"
    df["Peso Corporeo (kg)"] = pd.to_numeric(
        df["Peso Corporeo (kg)"], errors="coerce"
    ).fillna(0.0)
    df["Altezza (cm)"] = (
        pd.to_numeric(df["Altezza (cm)"], errors="coerce").fillna(0).astype(int)
    )
    df["Fame (1-10)"] = (
        pd.to_numeric(df["Fame (1-10)"], errors="coerce").fillna(5).astype(int)
    )
    df["Problemi Digestivi"] = (
        df["Problemi Digestivi"].fillna("Nessuno").astype(str).str.strip()
    )
    df["Dettagli Digestione / Alimentazione"] = (
        df["Dettagli Digestione / Alimentazione"].fillna("").astype(str)
    )

    return df[COLONNE_PROFILO]


def carica_scheda() -> pd.DataFrame:
    if os.path.exists(FILE_SCHEDA):
        df = pd.read_csv(FILE_SCHEDA)
    else:
        df = pd.DataFrame(columns=COLONNE_SCHEDA)

    for col in COLONNE_SCHEDA:
        if col not in df.columns:
            df[col] = 1 if col == "Ordine" else ""

    df["Atleta"] = df["Atleta"].fillna("").astype(str).str.strip().str.lower()
    df["Sessione"] = df["Sessione"].fillna("Sessione 1").astype(str).str.strip()
    df["Ordine"] = pd.to_numeric(df["Ordine"], errors="coerce").fillna(1).astype(int)
    df["Esercizio"] = df["Esercizio"].fillna("").astype(str).str.strip()
    df["Serie Target"] = df["Serie Target"].fillna("").astype(str).str.strip()
    df["Ripetizioni Target"] = df["Ripetizioni Target"].fillna("").astype(str).str.strip()
    df["RPE / Recupero"] = df["RPE / Recupero"].fillna("").astype(str).str.strip()
    df["Note Scheda"] = df["Note Scheda"].fillna("").astype(str).str.strip()

    return df[COLONNE_SCHEDA]


def riallinea_settimane_atleta(
    df_dati: pd.DataFrame,
    df_diario: pd.DataFrame,
    df_profilo: pd.DataFrame,
    atleta: str,
    giorni_sett: int,
):
    date_atleta = []
    if not df_dati.empty:
        date_atleta.extend(
            df_dati.loc[df_dati["Atleta"] == atleta, "Data"].dropna().tolist()
        )
    if not df_diario.empty:
        date_atleta.extend(
            df_diario.loc[df_diario["Atleta"] == atleta, "Data"].dropna().tolist()
        )
    if not df_profilo.empty:
        date_atleta.extend(
            df_profilo.loc[df_profilo["Atleta"] == atleta, "Data"].dropna().tolist()
        )

    if not df_dati.empty:
        mask_d = df_dati["Atleta"] == atleta
        df_dati.loc[mask_d, "Settimana"] = df_dati.loc[mask_d, "Data"].apply(
            lambda d: calcola_settimana_atleta(d, giorni_sett, date_atleta)
        )

    if not df_diario.empty:
        mask_di = df_diario["Atleta"] == atleta
        df_diario.loc[mask_di, "Settimana"] = df_diario.loc[mask_di, "Data"].apply(
            lambda d: calcola_settimana_atleta(d, giorni_sett, date_atleta)
        )

    if not df_profilo.empty:
        mask_p = df_profilo["Atleta"] == atleta
        df_profilo.loc[mask_p, "Settimana"] = df_profilo.loc[mask_p, "Data"].apply(
            lambda d: calcola_settimana_atleta(d, giorni_sett, date_atleta)
        )

    return df_dati, df_diario, df_profilo


df_utenti = carica_utenti()
df_dati = carica_dati_carichi()
df_diario = carica_diario()
df_profilo = carica_profilo()
df_scheda = carica_scheda()

if not df_dati.empty:
    for ath in [a for a in df_dati["Atleta"].unique().tolist() if a]:
        row_u = df_utenti[df_utenti["Username"] == ath]
        g_ath = int(row_u.iloc[0]["GiorniSettimana"]) if not row_u.empty else 4
        df_dati, df_diario, df_profilo = riallinea_settimane_atleta(
            df_dati, df_diario, df_profilo, ath, g_ath
        )

if "utente_loggato" not in st.session_state:
    st.session_state.utente_loggato = None

st.markdown(
    f"""
    <div class="rp-hero">
        {logo_html}
        <div>
            <span class="rp-hero-badge">RP Coaching System</span>
            <p class="rp-hero-title">RP Coaching — Performance & Coaching</p>
            <p class="rp-hero-sub">Settimane individuali dalla 1, sessioni divise, scheda atleta, progressi, peso e digestione</p>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# --- SCHERMATA DI ACCESSO / REGISTRAZIONE ---
if st.session_state.utente_loggato is None:
    tab_login, tab_reg = st.tabs(["🔐 Accedi", "✨ Registrati"])

    with tab_login:
        with st.form("form_login"):
            st.subheader("Accedi alla tua area")
            user_in = st.text_input("Nome Utente").strip().lower()
            pin_in = st.text_input("PIN personale", type="password")
            if st.form_submit_button("Entra", use_container_width=True):
                utente = df_utenti[df_utenti["Username"] == user_in]
                if utente.empty or utente.iloc[0]["PinHash"] != hash_pin(pin_in):
                    st.error("Nome utente o PIN errati.")
                elif (
                    user_in not in COACH_USERS
                    and str(utente.iloc[0]["Stato"]).strip().lower() != "attivo"
                ):
                    st.error(
                        "Account sospeso o abbonamento non rinnovato. Contatta il coach per riattivare l'accesso."
                    )
                else:
                    st.session_state.utente_loggato = user_in
                    st.rerun()

    with tab_reg:
        with st.form("form_reg"):
            st.subheader("Crea il tuo account")
            new_user = (
                st.text_input("Scegli un Nome Utente (usa 'coach' per l'area admin)")
                .strip()
                .lower()
            )
            giorni_reg = st.selectbox(
                "Quanti giorni ti alleni a settimana?", [1, 2, 3, 4, 5, 6, 7], index=3
            )
            new_pin = st.text_input("Scegli un PIN", type="password")
            conf_pin = st.text_input("Conferma PIN", type="password")
            if st.form_submit_button("Crea Account", use_container_width=True):
                if not new_user or not new_pin:
                    st.warning("Compila tutti i campi.")
                elif new_pin != conf_pin:
                    st.error("I due PIN non coincidono.")
                elif new_user in df_utenti["Username"].values:
                    st.error("Questo nome utente è già occupato.")
                else:
                    nuovo_ut = pd.DataFrame(
                        [[new_user, hash_pin(new_pin), "Attivo", "", str(giorni_reg)]],
                        columns=COLONNE_UTENTI,
                    )
                    df_utenti = pd.concat([df_utenti, nuovo_ut], ignore_index=True)
                    df_utenti.to_csv(FILE_UTENTI, index=False)
                    st.success("Account creato! Ora puoi accedere dalla scheda 'Accedi'.")

# --- LAVAGNA DEL COACH (ADMIN) ---
elif st.session_state.utente_loggato in COACH_USERS:
    col_titolo, col_out = st.columns([5, 1])
    with col_titolo:
        st.subheader("📋 Lavagna Coach — Controllo Atleti")
    with col_out:
        if st.button("Esci", use_container_width=True):
            st.session_state.utente_loggato = None
            st.rerun()

    if not df_dati.empty:
        m1, m2, m3, m4 = st.columns(4)
        with m1:
            st.metric("Atleti attivi", df_dati["Atleta"].nunique())
        with m2:
            st.metric("Giorni totali svolti", df_dati["Data"].nunique())
        with m3:
            st.metric("Serie registrate", len(df_dati))
        with m4:
            st.metric("Esercizi", df_dati["Esercizio"].nunique())

        st.divider()
        f1, f2, f3, f4 = st.columns(4)
        with f1:
            lista_atleti = ["Tutti gli atleti"] + sorted(
                [a for a in df_dati["Atleta"].unique().tolist() if a]
            )
            filtro_atleta = st.selectbox("Atleta", lista_atleti)
        with f2:
            lista_sett = ["Tutte le settimane"] + sorted(
                [s for s in df_dati["Settimana"].unique().tolist() if s]
            )
            filtro_sett = st.selectbox("Settimana", lista_sett)
        with f3:
            lista_sess = ["Tutte le sessioni"] + sorted(
                [s for s in df_dati["Sessione"].unique().tolist() if s]
            )
            filtro_sess = st.selectbox("Sessione", lista_sess)
        with f4:
            lista_es = ["Tutti gli esercizi"] + sorted(
                [e for e in df_dati["Esercizio"].unique().tolist() if e]
            )
            filtro_es = st.selectbox("Esercizio", lista_es)

        df_coach = df_dati.copy()
        if filtro_atleta != "Tutti gli atleti":
            df_coach = df_coach[df_coach["Atleta"] == filtro_atleta]
        if filtro_sett != "Tutte le settimane":
            df_coach = df_coach[df_coach["Settimana"] == filtro_sett]
        if filtro_sess != "Tutte le sessioni":
            df_coach = df_coach[df_coach["Sessione"] == filtro_sess]
        if filtro_es != "Tutti gli esercizi":
            df_coach = df_coach[df_coach["Esercizio"] == filtro_es]

        st.dataframe(
            df_coach.sort_values(
                by=["Data", "Sessione", "N_Serie"], ascending=[False, True, True]
            ),
            use_container_width=True,
            hide_index=True,
        )

        csv_completo = df_coach.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="📥 Esporta Registro Carichi (CSV)",
            data=csv_completo,
            file_name="registro_carichi_rp_coaching.csv",
            mime="text/csv",
        )
    else:
        st.info("Nessun carico registrato dagli atleti finora.")

    st.divider()
    tab_c1, tab_c2, tab_c3, tab_c4 = st.tabs(
        [
            "💬 Feedback & Note",
            "📄 Schede Atleti",
            "⚖️ Peso & Digestione",
            "🚫 Rinnovi & Espulsione",
        ]
    )

    with tab_c1:
        if not df_diario.empty:
            diario_coach = df_diario.copy()
            if "filtro_atleta" in locals() and filtro_atleta != "Tutti gli atleti":
                diario_coach = diario_coach[diario_coach["Atleta"] == filtro_atleta]
            if "filtro_sett" in locals() and filtro_sett != "Tutte le settimane":
                diario_coach = diario_coach[diario_coach["Settimana"] == filtro_sett]
            if "filtro_sess" in locals() and filtro_sess != "Tutte le sessioni":
                diario_coach = diario_coach[diario_coach["Sessione"] == filtro_sess]

            st.dataframe(
                diario_coach.sort_values(by="Data", ascending=False),
                use_container_width=True,
                hide_index=True,
            )

            note_attive = diario_coach[diario_coach["Note Coach"].str.strip() != ""]
            if not note_attive.empty:
                st.markdown("**Note dirette lasciate dagli atleti:**")
                for _, row in note_attive.sort_values(
                    by="Data", ascending=False
                ).iterrows():
                    st.markdown(
                        f"""
                        <div class="rp-card">
                            <strong>{row['Atleta'].capitalize()}</strong> · <code>{row['Data']}</code> · {row['Settimana']} · {row['Sessione']}<br/>
                            <small>Voto: <strong>{row['Voto Allenamento']}/10</strong> · Fatica: <strong>{row['Fatica']}/10</strong> · Stress: <strong>{row['Stress']}/10</strong> · Sonno: <strong>{row['Sonno']}/10</strong></small><br/>
                            <p style="margin:8px 0 0 0;">“{row['Note Coach']}”</p>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
        else:
            st.info("Nessun feedback di sessione inviato finora.")

    with tab_c2:
        if not df_scheda.empty:
            scheda_coach = df_scheda.copy()
            if "filtro_atleta" in locals() and filtro_atleta != "Tutti gli atleti":
                scheda_coach = scheda_coach[scheda_coach["Atleta"] == filtro_atleta]
            st.dataframe(
                scheda_coach.sort_values(by=["Atleta", "Sessione", "Ordine"]),
                use_container_width=True,
                hide_index=True,
            )
        else:
            st.info("Nessuna scheda trascritta dagli atleti finora.")

    with tab_c3:
        if not df_profilo.empty:
            prof_coach = df_profilo.copy()
            if "filtro_atleta" in locals() and filtro_atleta != "Tutti gli atleti":
                prof_coach = prof_coach[prof_coach["Atleta"] == filtro_atleta]
            if "filtro_sett" in locals() and filtro_sett != "Tutte le settimane":
                prof_coach = prof_coach[prof_coach["Settimana"] == filtro_sett]

            st.dataframe(
                prof_coach.sort_values(by="Data", ascending=False),
                use_container_width=True,
                hide_index=True,
            )
        else:
            st.info("Nessun check fisico o digestivo registrato dagli atleti finora.")

    with tab_c4:
        st.markdown("#### Gestione rinnovi, sospensione e rimozione atleti")
        st.caption(
            "Se un atleta non rinnova, impostalo su **Sospeso** per bloccarne l'accesso o **Elimina account** per rimuoverlo."
        )

        atleti_gestibili = df_utenti[
            ~df_utenti["Username"].isin(COACH_USERS)
        ].copy()

        if not atleti_gestibili.empty:
            st.dataframe(
                atleti_gestibili[
                    ["Username", "Stato", "Scadenza", "GiorniSettimana"]
                ],
                use_container_width=True,
                hide_index=True,
            )

            with st.form("form_gestione_rinnovo"):
                ga1, ga2, ga3 = st.columns([2, 1.5, 1.5])
                with ga1:
                    target_atleta = st.selectbox(
                        "Seleziona atleta",
                        sorted(atleti_gestibili["Username"].unique().tolist()),
                    )
                with ga2:
                    nuovo_stato = st.selectbox(
                        "Stato accesso", ["Attivo", "Sospeso (Non rinnovato)"]
                    )
                with ga3:
                    scadenza_input = st.text_input(
                        "Data scadenza (opzionale)",
                        placeholder="es. 2026-12-31",
                    )

                azione_scelta = st.radio(
                    "Azione",
                    ["Aggiorna stato / scadenza", "Elimina account definitivamente"],
                    horizontal=True,
                )

                if st.form_submit_button(
                    "Applica modifica", use_container_width=True
                ):
                    if azione_scelta == "Elimina account definitivamente":
                        df_utenti = df_utenti[
                            df_utenti["Username"] != target_atleta
                        ].reset_index(drop=True)
                        df_utenti.to_csv(FILE_UTENTI, index=False)
                        st.success(f"Account di '{target_atleta}' eliminato.")
                        st.rerun()
                    else:
                        stato_salvato = (
                            "Sospeso"
                            if nuovo_stato.startswith("Sospeso")
                            else "Attivo"
                        )
                        idx_ut = df_utenti[
                            df_utenti["Username"] == target_atleta
                        ].index
                        df_utenti.loc[idx_ut, "Stato"] = stato_salvato
                        if scadenza_input.strip():
                            df_utenti.loc[idx_ut, "Scadenza"] = scadenza_input.strip()
                        df_utenti.to_csv(FILE_UTENTI, index=False)
                        st.success(
                            f"Aggiornato '{target_atleta}': stato = {stato_salvato}."
                        )
                        st.rerun()
        else:
            st.info("Non ci sono account atleta registrati al momento.")

# --- AREA PERSONALE DELL'ATLETA ---
else:
    atleta = st.session_state.utente_loggato
    riga_ut = df_utenti[df_utenti["Username"] == atleta]
    giorni_sett_attuale = (
        int(riga_ut.iloc[0]["GiorniSettimana"]) if not riga_ut.empty else 4
    )

    col_titolo, col_out = st.columns([5, 1])
    with col_titolo:
        st.subheader(f"🏋️ Area Atleta — {atleta.capitalize()}")
    with col_out:
        if st.button("Esci", use_container_width=True):
            st.session_state.utente_loggato = None
            st.rerun()

    with st.expander(
        f"⚙️ Frequenza settimanale attuale: {giorni_sett_attuale} giorni / settimana",
        expanded=False,
    ):
        nuovi_giorni_sett = st.select_slider(
            "Quanti giorni ti alleni a settimana?",
            options=[1, 2, 3, 4, 5, 6, 7],
            value=giorni_sett_attuale,
        )
        if st.button("Salva giorni a settimana", key="btn_save_giorni_sett"):
            if not riga_ut.empty:
                df_utenti.loc[
                    df_utenti["Username"] == atleta, "GiorniSettimana"
                ] = str(nuovi_giorni_sett)
                df_utenti.to_csv(FILE_UTENTI, index=False)
            df_dati, df_diario, df_profilo = riallinea_settimane_atleta(
                df_dati, df_diario, df_profilo, atleta, nuovi_giorni_sett
            )
            df_dati.to_csv(FILE_DATI, index=False)
            df_diario.to_csv(FILE_DIARIO, index=False)
            df_profilo.to_csv(FILE_PROFILO, index=False)
            st.success(
                f"Impostati {nuovi_giorni_sett} giorni a settimana e ricalcolate le settimane dalla Settimana 1."
            )
            st.rerun()

    opzioni_sessioni = opzioni_sessioni_da_giorni(giorni_sett_attuale)
    date_atleta_lista = []
    if not df_dati.empty:
        date_atleta_lista.extend(
            df_dati.loc[df_dati["Atleta"] == atleta, "Data"].dropna().tolist()
        )
    if not df_diario.empty:
        date_atleta_lista.extend(
            df_diario.loc[df_diario["Atleta"] == atleta, "Data"].dropna().tolist()
        )
    if not df_profilo.empty:
        date_atleta_lista.extend(
            df_profilo.loc[df_profilo["Atleta"] == atleta, "Data"].dropna().tolist()
        )

    tab_carichi, tab_scheda, tab_sessione, tab_check = st.tabs(
        [
            "➕ Registra Serie",
            "📄 Trascrivi Scheda",
            "🩺 Voto, Fatica, Stress & Note",
            "⚖️ Peso, Altezza & Digestione",
        ]
    )

    # --- TAB 1: REGISTRAZIONE SINGOLE SERIE ---
    with tab_carichi:
        st.markdown("#### Inserisci ogni singola serie della sessione")

        top1, top2 = st.columns([2, 3])
        with top1:
            data = st.date_input("Giorno allenamento", value=datetime.date.today())
        with top2:
            scelta_sessione = st.selectbox("Sessione", opzioni_sessioni)

        sessione_personalizzata = ""
        if scelta_sessione == "Sessione Personalizzata...":
            sessione_personalizzata = st.text_input(
                "Scrivi il nome della sessione (es. Giorno 3 - Spinta & Spalle)"
            )

        sessione_corrente = (
            sessione_personalizzata.strip()
            if scelta_sessione == "Sessione Personalizzata..."
            else scelta_sessione
        )
        settimana_calcolata = calcola_settimana_atleta(
            str(data), giorni_sett_attuale, date_atleta_lista + [str(data)]
        )
        st.caption(
            f"🗓️ Microciclo calcolato per **{atleta.capitalize()}**: **{settimana_calcolata}** · Sessione: **{sessione_corrente or '—'}**"
        )

        scelta_esercizio = st.selectbox("Esercizio", LISTA_ESERCIZI_ESTESA)
        esercizio_personalizzato = ""
        if scelta_esercizio == "Altro (scrivi tu...)":
            esercizio_personalizzato = st.text_input(
                "Scrivi il nome dell'esercizio personalizzato"
            )

        esercizio_corrente = (
            esercizio_personalizzato.strip()
            if scelta_esercizio == "Altro (scrivi tu...)"
            else scelta_esercizio
        )

        serie_gia_fatte = df_dati[
            (df_dati["Atleta"] == atleta)
            & (df_dati["Data"] == str(data))
            & (df_dati["Sessione"] == sessione_corrente)
            & (df_dati["Esercizio"] == esercizio_corrente)
        ]
        prossima_serie = (
            int(serie_gia_fatte["N_Serie"].max()) + 1
            if not serie_gia_fatte.empty
            else 1
        )

        if not serie_gia_fatte.empty:
            st.caption(
                f"📌 Già registrate **{len(serie_gia_fatte)} serie** di *{esercizio_corrente}* in *{sessione_corrente}* il {data}. Prossima: **Serie {prossima_serie}**."
            )

        with st.form("form_singola_serie", clear_on_submit=True):
            s1, s2, s3, s4 = st.columns([1.1, 1.3, 1.3, 2.3])
            with s1:
                n_serie = st.number_input(
                    "Serie n°", min_value=1, step=1, value=prossima_serie
                )
            with s2:
                peso = st.number_input("Peso (kg)", min_value=0.0, step=0.5)
            with s3:
                reps = st.number_input("Ripetizioni", min_value=1, step=1, value=8)
            with s4:
                rpe = st.selectbox(
                    "RPE / RIR",
                    [
                        "RPE 10 (Cedimento)",
                        "RPE 9.5 (1 RIR)",
                        "RPE 9 (2 RIR)",
                        "RPE 8 (3 RIR)",
                        "RPE 7 o meno (Facile)",
                    ],
                )

            note = st.text_input(
                "Nota tecnica sulla serie (es. fermo 2'', chiusura pulita, ecc.)"
            )

            if st.form_submit_button("✅ Salva serie", use_container_width=True):
                if esercizio_corrente and sessione_corrente:
                    rm_stimato = calcola_1rm(peso, reps)
                    nuova_riga = pd.DataFrame(
                        [
                            [
                                atleta,
                                settimana_calcolata,
                                sessione_corrente,
                                esercizio_corrente,
                                int(n_serie),
                                float(peso),
                                1,
                                int(reps),
                                rpe,
                                rm_stimato,
                                str(data),
                                note.strip(),
                            ]
                        ],
                        columns=COLONNE_DATI,
                    )
                    df_dati = pd.concat([df_dati, nuova_riga], ignore_index=True)
                    df_dati, df_diario, df_profilo = riallinea_settimane_atleta(
                        df_dati, df_diario, df_profilo, atleta, giorni_sett_attuale
                    )
                    df_dati.to_csv(FILE_DATI, index=False)
                    df_diario.to_csv(FILE_DIARIO, index=False)
                    df_profilo.to_csv(FILE_PROFILO, index=False)
                    st.success(
                        f"Serie {int(n_serie)} salvata! {esercizio_corrente}: {peso} kg × {reps} rip (1RM stimato: {rm_stimato} kg)"
                    )
                    st.rerun()
                else:
                    st.warning("Inserisci correttamente la sessione e l'esercizio.")

        serie_del_giorno = df_dati[
            (df_dati["Atleta"] == atleta) & (df_dati["Data"] == str(data))
        ].copy()
        if not serie_del_giorno.empty:
            st.markdown(f"**📋 Serie registrate il {data}:**")
            st.dataframe(
                serie_del_giorno[
                    [
                        "Settimana",
                        "Sessione",
                        "Esercizio",
                        "N_Serie",
                        "Peso (kg)",
                        "Ripetizioni",
                        "RPE / RIR",
                        "1RM Stimato (kg)",
                        "Note",
                    ]
                ].sort_values(by=["Sessione", "Esercizio", "N_Serie"]),
                use_container_width=True,
                hide_index=True,
            )

    # --- TAB 2: TRASCRIZIONE SCHEDA ---
    with tab_scheda:
        st.markdown("#### Trascrivi la tua scheda di allenamento")
        st.caption(
            "Inserisci gli esercizi previsti per ciascuna sessione così hai sempre la scheda a portata di mano e il coach può consultarla."
        )

        with st.form("form_trascrivi_scheda", clear_on_submit=True):
            sc1, sc2 = st.columns([2, 1])
            with sc1:
                sess_scheda = st.selectbox(
                    "Sessione della scheda",
                    [s for s in opzioni_sessioni if s != "Sessione Personalizzata..."]
                    + ["Sessione Extra..."],
                )
            with sc2:
                ordine_es = st.number_input("Ordine", min_value=1, step=1, value=1)

            sess_scheda_extra = ""
            if sess_scheda == "Sessione Extra...":
                sess_scheda_extra = st.text_input("Nome sessione scheda")

            es_scheda_sel = st.selectbox(
                "Esercizio in scheda", LISTA_ESERCIZI_ESTESA, key="sel_es_scheda"
            )
            es_scheda_custom = st.text_input(
                "Oppure scrivi nome esercizio (se scelto 'Altro')"
            )

            st1, st2, st3 = st.columns(3)
            with st1:
                serie_target = st.text_input("Serie (es. 4)", value="3")
            with st2:
                reps_target = st.text_input("Ripetizioni (es. 8-10)", value="8-10")
            with st3:
                rpe_rec_target = st.text_input(
                    "RPE / Recupero (es. RPE 8 · 2')", value="RPE 8 · 2'"
                )

            note_scheda = st.text_input("Note esecuzione / target progressione")

            if st.form_submit_button(
                "➕ Aggiungi riga alla scheda", use_container_width=True
            ):
                sess_fin = (
                    sess_scheda_extra.strip()
                    if sess_scheda == "Sessione Extra..."
                    else sess_scheda
                )
                es_fin = (
                    es_scheda_custom.strip()
                    if es_scheda_sel == "Altro (scrivi tu...)"
                    else es_scheda_sel
                )
                if sess_fin and es_fin:
                    nuova_riga_sch = pd.DataFrame(
                        [
                            [
                                atleta,
                                sess_fin,
                                int(ordine_es),
                                es_fin,
                                serie_target.strip(),
                                reps_target.strip(),
                                rpe_rec_target.strip(),
                                note_scheda.strip(),
                            ]
                        ],
                        columns=COLONNE_SCHEDA,
                    )
                    df_scheda = pd.concat(
                        [df_scheda, nuova_riga_sch], ignore_index=True
                    )
                    df_scheda.to_csv(FILE_SCHEDA, index=False)
                    st.success(f"Aggiunto '{es_fin}' a {sess_fin}.")
                    st.rerun()
                else:
                    st.warning("Specifica sessione ed esercizio.")

        mia_scheda = df_scheda[df_scheda["Atleta"] == atleta].copy()
        if not mia_scheda.empty:
            sessioni_in_scheda = ["Tutte le sessioni"] + sorted(
                mia_scheda["Sessione"].unique().tolist()
            )
            filtro_sch_sess = st.selectbox(
                "Visualizza sessione della scheda", sessioni_in_scheda
            )
            mostra_sch = mia_scheda.copy()
            if filtro_sch_sess != "Tutte le sessioni":
                mostra_sch = mostra_sch[mostra_sch["Sessione"] == filtro_sch_sess]

            st.dataframe(
                mostra_sch.drop(columns=["Atleta"]).sort_values(
                    by=["Sessione", "Ordine"]
                ),
                use_container_width=True,
                hide_index=True,
            )

            if st.button("🗑️ Rimuovi ultima riga trascritta"):
                ultimo_idx_sch = mia_scheda.index[-1]
                df_scheda = df_scheda.drop(ultimo_idx_sch)
                df_scheda.to_csv(FILE_SCHEDA, index=False)
                st.rerun()
        else:
            st.info("Non hai ancora trascritto nessuna riga della tua scheda.")

    # --- TAB 3: VOTO, FATICA, STRESS & NOTE COACH ---
    with tab_sessione:
        with st.form("feedback_sessione", clear_on_submit=True):
            st.markdown("#### Valutazione della singola sessione")

            s_col1, s_col2 = st.columns(2)
            with s_col1:
                data_sessione = st.date_input(
                    "Giorno della sessione", value=datetime.date.today()
                )
            with s_col2:
                sessione_fb = st.selectbox("Sessione", opzioni_sessioni)

            sessione_fb_custom = ""
            if sessione_fb == "Sessione Personalizzata...":
                sessione_fb_custom = st.text_input("Nome sessione personalizzata")

            v1, v2, v3, v4 = st.columns(4)
            with v1:
                voto_allenamento = st.slider("Voto (1–10)", 1, 10, 8)
            with v2:
                fatica = st.slider("Fatica (1–10)", 1, 10, 5)
            with v3:
                stress = st.slider("Stress (1–10)", 1, 10, 4)
            with v4:
                sonno = st.slider("Sonno (1–10)", 1, 10, 7)

            note_coach = st.text_area(
                "Note per il coach (sensazioni, eventuali fastidi, richieste sulla scheda)",
                height=95,
            )

            if st.form_submit_button(
                "💾 Salva feedback sessione", use_container_width=True
            ):
                sess_fb_fin = (
                    sessione_fb_custom.strip()
                    if sessione_fb == "Sessione Personalizzata..."
                    else sessione_fb
                )
                sett_sess = calcola_settimana_atleta(
                    str(data_sessione),
                    giorni_sett_attuale,
                    date_atleta_lista + [str(data_sessione)],
                )
                nuovo_fb = pd.DataFrame(
                    [
                        [
                            atleta,
                            sett_sess,
                            str(data_sessione),
                            sess_fb_fin or "Sessione 1",
                            int(voto_allenamento),
                            int(fatica),
                            int(stress),
                            int(sonno),
                            note_coach.strip(),
                        ]
                    ],
                    columns=COLONNE_DIARIO,
                )
                df_diario = pd.concat([df_diario, nuovo_fb], ignore_index=True)
                df_dati, df_diario, df_profilo = riallinea_settimane_atleta(
                    df_dati, df_diario, df_profilo, atleta, giorni_sett_attuale
                )
                df_diario.to_csv(FILE_DIARIO, index=False)
                st.success("Feedback della sessione e note al coach salvati!")
                st.rerun()

        miei_diari = df_diario[df_diario["Atleta"] == atleta].copy()
        if not miei_diari.empty:
            st.markdown("#### Storico valutazioni sessione")
            st.dataframe(
                miei_diari.drop(columns=["Atleta"]).sort_values(
                    by="Data", ascending=False
                ),
                use_container_width=True,
                hide_index=True,
            )

    # --- TAB 4: PESO, ALTEZZA, FAME & PROBLEMI DIGESTIVI ---
    with tab_check:
        miei_prof = df_profilo[df_profilo["Atleta"] == atleta].copy()
        altezza_default = (
            int(miei_prof.iloc[-1]["Altezza (cm)"])
            if not miei_prof.empty and int(miei_prof.iloc[-1]["Altezza (cm)"]) > 0
            else 175
        )
        peso_default = (
            float(miei_prof.iloc[-1]["Peso Corporeo (kg)"])
            if not miei_prof.empty
            and float(miei_prof.iloc[-1]["Peso Corporeo (kg)"]) > 0
            else 75.0
        )

        with st.form("form_profilo_benessere", clear_on_submit=False):
            st.markdown("#### Dati fisici, appetito e stato digestivo")

            p1, p2, p3 = st.columns(3)
            with p1:
                data_check = st.date_input(
                    "Data rilevazione", value=datetime.date.today()
                )
            with p2:
                peso_corporeo = st.number_input(
                    "Peso corporeo (kg)",
                    min_value=30.0,
                    max_value=250.0,
                    step=0.1,
                    value=peso_default,
                )
            with p3:
                altezza_cm = st.number_input(
                    "Altezza (cm)",
                    min_value=120,
                    max_value=230,
                    step=1,
                    value=altezza_default,
                )

            b1, b2 = st.columns([1.2, 1.8])
            with b1:
                fame = st.slider("Livello di fame (1–10)", 1, 10, 6)
            with b2:
                problemi_digestivi = st.selectbox(
                    "Problemi digestivi",
                    [
                        "Nessuno (digestione regolare)",
                        "Gonfiore addominale",
                        "Pesantezza post-pasto",
                        "Reflusso / acidità",
                        "Nausea / scarso appetito",
                        "Irregolarità intestinale",
                        "Altro (specifica sotto)",
                    ],
                )

            dettagli_digestione = st.text_area(
                "Note su fame, pasti o digestione (es. orari, alimenti che danno fastidio)",
                height=85,
            )

            if st.form_submit_button(
                "📌 Salva check peso & benessere", use_container_width=True
            ):
                sett_check = calcola_settimana_atleta(
                    str(data_check),
                    giorni_sett_attuale,
                    date_atleta_lista + [str(data_check)],
                )
                nuovo_prof = pd.DataFrame(
                    [
                        [
                            atleta,
                            str(data_check),
                            sett_check,
                            float(peso_corporeo),
                            int(altezza_cm),
                            int(fame),
                            problemi_digestivi,
                            dettagli_digestione.strip(),
                        ]
                    ],
                    columns=COLONNE_PROFILO,
                )
                df_profilo = pd.concat([df_profilo, nuovo_prof], ignore_index=True)
                df_dati, df_diario, df_profilo = riallinea_settimane_atleta(
                    df_dati, df_diario, df_profilo, atleta, giorni_sett_attuale
                )
                df_profilo.to_csv(FILE_PROFILO, index=False)
                st.success("Check fisico e digestivo salvato con successo!")
                st.rerun()

        miei_prof = df_profilo[df_profilo["Atleta"] == atleta].copy()
        if not miei_prof.empty:
            ultimo = miei_prof.iloc[-1]
            bmi = (
                round(
                    ultimo["Peso Corporeo (kg)"]
                    / ((ultimo["Altezza (cm)"] / 100.0) ** 2),
                    1,
                )
                if ultimo["Altezza (cm)"] > 0
                else 0.0
            )
            c_p1, c_p2, c_p3, c_p4 = st.columns(4)
            with c_p1:
                st.metric("Ultimo peso", f"{ultimo['Peso Corporeo (kg)']} kg")
            with c_p2:
                st.metric("Altezza", f"{ultimo['Altezza (cm)']} cm")
            with c_p3:
                st.metric("BMI indicativo", f"{bmi}")
            with c_p4:
                st.metric("Fame", f"{ultimo['Fame (1-10)']}/10")

            if len(miei_prof) > 1:
                st.line_chart(miei_prof.set_index("Data")["Peso Corporeo (kg)"])

            st.dataframe(
                miei_prof.drop(columns=["Atleta"]).sort_values(
                    by="Data", ascending=False
                ),
                use_container_width=True,
                hide_index=True,
            )

    # --- STORICO GIORNI, SETTIMANE & PROGRESSO ---
    st.divider()
    miei_dati = df_dati[df_dati["Atleta"] == atleta].copy()
    miei_diari = df_diario[df_diario["Atleta"] == atleta].copy()
    st.subheader("📈 Totale Giorni, Sessioni & Progresso")

    if not miei_dati.empty:
        totale_giorni_allenamento = miei_dati["Data"].nunique()
        totale_serie_storico = len(miei_dati)
        volume_storico = (
            miei_dati["Peso (kg)"] * miei_dati["Serie"] * miei_dati["Ripetizioni"]
        ).sum()
        best_1rm_storico = miei_dati["1RM Stimato (kg)"].max()

        g_m1, g_m2, g_m3, g_m4 = st.columns(4)
        with g_m1:
            st.metric("Giorni di allenamento", totale_giorni_allenamento)
        with g_m2:
            st.metric("Serie totali", totale_serie_storico)
        with g_m3:
            st.metric("Volume totale", f"{volume_storico:,.0f} kg")
        with g_m4:
            st.metric("Miglior 1RM", f"{best_1rm_storico} kg")

        f_s1, f_s2, f_s3, f_s4 = st.columns(4)
        with f_s1:
            settimane_disp = ["Tutte le settimane"] + sorted(
                [s for s in miei_dati["Settimana"].unique().tolist() if s]
            )
            scelta_sett = st.selectbox("Settimana", settimane_disp)
        with f_s2:
            base_sess = (
                miei_dati[miei_dati["Settimana"] == scelta_sett]
                if scelta_sett != "Tutte le settimane"
                else miei_dati
            )
            sessioni_disp = ["Tutte le sessioni"] + sorted(
                [s for s in base_sess["Sessione"].unique().tolist() if s]
            )
            scelta_filtro_sess = st.selectbox("Sessione", sessioni_disp)
        with f_s3:
            date_disponibili = ["Tutti i giorni"] + sorted(
                [d for d in base_sess["Data"].unique().tolist() if d], reverse=True
            )
            scelta_filtro_data = st.selectbox("Giorno", date_disponibili)
        with f_s4:
            esercizi_disponibili = ["Tutti gli esercizi"] + sorted(
                [e for e in base_sess["Esercizio"].unique().tolist() if e]
            )
            scelta_es = st.selectbox("Esercizio", esercizi_disponibili)

        dati_mostrati = miei_dati.copy()
        if scelta_sett != "Tutte le settimane":
            dati_mostrati = dati_mostrati[dati_mostrati["Settimana"] == scelta_sett]
        if scelta_filtro_sess != "Tutte le sessioni":
            dati_mostrati = dati_mostrati[
                dati_mostrati["Sessione"] == scelta_filtro_sess
            ]
        if scelta_filtro_data != "Tutti i giorni":
            dati_mostrati = dati_mostrati[dati_mostrati["Data"] == scelta_filtro_data]
        if scelta_es != "Tutti gli esercizi":
            dati_mostrati = dati_mostrati[dati_mostrati["Esercizio"] == scelta_es]

        if scelta_filtro_data != "Tutti i giorni":
            fb_giorno = miei_diari[miei_diari["Data"] == scelta_filtro_data]
            if not fb_giorno.empty:
                ultima_fb = fb_giorno.iloc[-1]
                st.markdown(
                    f"""
                    <div class="rp-card">
                        <strong>Feedback sessione · {scelta_filtro_data} ({ultima_fb['Sessione']})</strong><br/>
                        Voto: <strong>{ultima_fb['Voto Allenamento']}/10</strong> ·
                        Fatica: <strong>{ultima_fb['Fatica']}/10</strong> ·
                        Stress: <strong>{ultima_fb['Stress']}/10</strong> ·
                        Sonno: <strong>{ultima_fb['Sonno']}/10</strong><br/>
                        <small>Note coach: {ultima_fb['Note Coach'] or 'Nessuna nota inserita'}</small>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

        if scelta_es != "Tutti gli esercizi":
            serie_prog = miei_dati[miei_dati["Esercizio"] == scelta_es].sort_values(
                by="Data"
            )
            if len(serie_prog) > 1:
                andamento_1rm = serie_prog.groupby("Data", as_index=True)[
                    "1RM Stimato (kg)"
                ].max()
                andamento_peso = serie_prog.groupby("Data", as_index=True)[
                    "Peso (kg)"
                ].max()
                delta_1rm = round(
                    float(andamento_1rm.iloc[-1] - andamento_1rm.iloc[0]), 1
                )
                st.caption(
                    f"Progresso {scelta_es} · Variazione 1RM stimato dal primo al più recente giorno: {delta_1rm:+g} kg"
                )
                p_col1, p_col2 = st.columns(2)
                with p_col1:
                    st.caption("1RM Stimato (kg)")
                    st.line_chart(andamento_1rm)
                with p_col2:
                    st.caption("Carico massimo di giornata (kg)")
                    st.line_chart(andamento_peso)
        else:
            vol_giorno = miei_dati.groupby("Data", as_index=True).apply(
                lambda g_df: (
                    g_df["Peso (kg)"] * g_df["Serie"] * g_df["Ripetizioni"]
                ).sum(),
                include_groups=False,
            )
            if len(vol_giorno) > 1:
                st.caption("Progresso volume giornaliero (kg)")
                st.line_chart(vol_giorno)

        st.dataframe(
            dati_mostrati[
                [
                    "Settimana",
                    "Sessione",
                    "Data",
                    "Esercizio",
                    "N_Serie",
                    "Peso (kg)",
                    "Ripetizioni",
                    "RPE / RIR",
                    "1RM Stimato (kg)",
                    "Note",
                ]
            ].sort_values(
                by=["Data", "Sessione", "Esercizio", "N_Serie"],
                ascending=[False, True, True, True],
            ),
            use_container_width=True,
            hide_index=True,
        )

        act1, act2 = st.columns(2)
        with act1:
            csv_atleta = (
                miei_dati.drop(columns=["Atleta"]).to_csv(index=False).encode("utf-8")
            )
            st.download_button(
                label="📥 Scarica storico completo (CSV)",
                data=csv_atleta,
                file_name=f"storico_allenamento_{atleta}.csv",
                mime="text/csv",
                use_container_width=True,
            )
        with act2:
            if st.button("🗑️ Elimina ultima serie inserita", use_container_width=True):
                ultimo_indice = miei_dati.index[-1]
                df_dati = df_dati.drop(ultimo_indice)
                df_dati.to_csv(FILE_DATI, index=False)
                st.rerun()
    else:
        st.info("Non hai ancora registrato nessuna serie. Inizia dalla prima scheda qui sopra.")

    st.markdown(
        """
        <div class="rp-card-soft">
            <strong>RP Coaching</strong><br/>
            <small>Sotto la guida del branco non esistono limiti, solo nuovi traguardi da conquistare: stringi i denti, spingi oltre ogni ostacolo e fai ruggire la tua forza ad ogni singola ripetizione.</small>
        </div>
        """,
        unsafe_allow_html=True,
    )
