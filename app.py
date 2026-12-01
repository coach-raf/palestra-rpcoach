import datetime
import hashlib
import os
import pandas as pd
import streamlit as st

FILE_UTENTI = "utenti.csv"
FILE_DATI = "carichi_atleti.csv"
FILE_DIARIO = "diario_sessioni.csv"
FILE_PROFILO = "profilo_benessere.csv"
FILE_PRESENZE = "presenze_atleti.csv"

COLONNE_UTENTI = ["Username", "PinHash", "Stato", "Scadenza"]

COLONNE_DATI = [
    "Atleta",
    "Settimana",
    "Split",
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
    "Split",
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

COLONNE_PRESENZE = [
    "Atleta",
    "Data",
    "Settimana",
    "Ora",
    "Luogo / Modalità",
    "Stato Presenza",
    "Note",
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

st.set_page_config(
    page_title="RP Coaching - Performance & Coaching",
    page_icon="🐺",
    layout="centered",
)

st.markdown(
    """
    <style>
        .block-container {
            padding-top: 1.8rem;
            padding-bottom: 3rem;
            max-width: 860px;
        }
        .rp-hero {
            background: linear-gradient(135deg, #111318 0%, #1e222b 60%, #2a1820 100%);
            border: 1px solid rgba(255, 255, 255, 0.09);
            border-left: 5px solid #e11d48;
            border-radius: 16px;
            padding: 20px 22px;
            margin-bottom: 20px;
            box-shadow: 0 8px 24px rgba(0, 0, 0, 0.22);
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


def ricava_settimana_da_data(data_str: str) -> str:
    try:
        dt = datetime.date.fromisoformat(str(data_str).strip()[:10])
        iso_year, iso_week, _ = dt.isocalendar()
        return f"Settimana {iso_week:02d} ({iso_year})"
    except Exception:
        oggi = datetime.date.today()
        iso_year, iso_week, _ = oggi.isocalendar()
        return f"Settimana {iso_week:02d} ({iso_year})"


def carica_utenti() -> pd.DataFrame:
    if os.path.exists(FILE_UTENTI):
        df = pd.read_csv(FILE_UTENTI, dtype=str).fillna("")
    else:
        df = pd.DataFrame(columns=COLONNE_UTENTI)

    for col in COLONNE_UTENTI:
        if col not in df.columns:
            df[col] = "Attivo" if col == "Stato" else ""

    df["Username"] = df["Username"].astype(str).str.strip().str.lower()
    df["PinHash"] = df["PinHash"].astype(str).str.strip()
    df["Stato"] = df["Stato"].astype(str).str.strip()
    df.loc[df["Stato"] == "", "Stato"] = "Attivo"
    df["Scadenza"] = df["Scadenza"].astype(str).str.strip()

    return df[COLONNE_UTENTI]


def carica_dati_carichi() -> pd.DataFrame:
    if os.path.exists(FILE_DATI):
        df = pd.read_csv(FILE_DATI)
    else:
        df = pd.DataFrame(columns=COLONNE_DATI)

    for col in COLONNE_DATI:
        if col not in df.columns:
            if col == "Split":
                df[col] = "Generico"
            elif col == "Settimana":
                df[col] = ""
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
    df["Settimana"] = df["Settimana"].fillna("").astype(str).str.strip()
    mask_sett_vuota = df["Settimana"] == ""
    df.loc[mask_sett_vuota, "Settimana"] = df.loc[mask_sett_vuota, "Data"].apply(
        ricava_settimana_da_data
    )

    df["Split"] = df["Split"].fillna("Generico").astype(str).str.strip()
    df.loc[df["Split"] == "", "Split"] = "Generico"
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
            if col in ["Voto Allenamento", "Fatica", "Stress", "Sonno"]:
                df[col] = 0
            else:
                df[col] = ""

    df["Atleta"] = df["Atleta"].fillna("").astype(str).str.strip().str.lower()
    df["Data"] = df["Data"].fillna("").astype(str).str.strip()
    df["Settimana"] = df["Settimana"].fillna("").astype(str).str.strip()
    mask_sett = df["Settimana"] == ""
    df.loc[mask_sett, "Settimana"] = df.loc[mask_sett, "Data"].apply(
        ricava_settimana_da_data
    )
    df["Split"] = df["Split"].fillna("Generico").astype(str).str.strip()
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
    df["Settimana"] = df["Settimana"].fillna("").astype(str).str.strip()
    mask_sett = df["Settimana"] == ""
    df.loc[mask_sett, "Settimana"] = df.loc[mask_sett, "Data"].apply(
        ricava_settimana_da_data
    )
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


def carica_presenze() -> pd.DataFrame:
    if os.path.exists(FILE_PRESENZE):
        df = pd.read_csv(FILE_PRESENZE)
    else:
        df = pd.DataFrame(columns=COLONNE_PRESENZE)

    for col in COLONNE_PRESENZE:
        if col not in df.columns:
            if col == "Settimana":
                df[col] = ""
            elif col == "Stato Presenza":
                df[col] = "Presente"
            else:
                df[col] = ""

    df["Atleta"] = df["Atleta"].fillna("").astype(str).str.strip().str.lower()
    df["Data"] = df["Data"].fillna("").astype(str).str.strip()
    df["Settimana"] = df["Settimana"].fillna("").astype(str).str.strip()
    mask_sett = df["Settimana"] == ""
    df.loc[mask_sett, "Settimana"] = df.loc[mask_sett, "Data"].apply(
        ricava_settimana_da_data
    )
    df["Ora"] = df["Ora"].fillna("").astype(str).str.strip()
    df["Luogo / Modalità"] = df["Luogo / Modalità"].fillna("Palestra").astype(str)
    df["Stato Presenza"] = df["Stato Presenza"].fillna("Presente").astype(str)
    df["Note"] = df["Note"].fillna("").astype(str)

    return df[COLONNE_PRESENZE]


df_utenti = carica_utenti()
df_dati = carica_dati_carichi()
df_diario = carica_diario()
df_profilo = carica_profilo()
df_presenze = carica_presenze()

if "utente_loggato" not in st.session_state:
    st.session_state.utente_loggato = None

settimana_corrente = ricava_settimana_da_data(str(datetime.date.today()))

st.markdown(
    f"""
    <div class="rp-hero">
        <span class="rp-hero-badge">🐺 RP Coaching System · {settimana_corrente}</span>
        <p class="rp-hero-title">RP Coaching — Performance & Coaching</p>
        <p class="rp-hero-sub">Sessioni settimanali, singole serie, presenze, abbonamenti, peso e digestione</p>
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
                        [[new_user, hash_pin(new_pin), "Attivo", ""]],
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
            st.metric("Settimane tracciate", df_dati["Settimana"].nunique())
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
                [s for s in df_dati["Settimana"].unique().tolist() if s], reverse=True
            )
            filtro_sett = st.selectbox("Settimana", lista_sett)
        with f3:
            lista_date = ["Tutte le date"] + sorted(
                [d for d in df_dati["Data"].unique().tolist() if d], reverse=True
            )
            filtro_data = st.selectbox("Giorno", lista_date)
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
        if filtro_data != "Tutte le date":
            df_coach = df_coach[df_coach["Data"] == filtro_data]
        if filtro_es != "Tutti gli esercizi":
            df_coach = df_coach[df_coach["Esercizio"] == filtro_es]

        st.dataframe(
            df_coach.sort_values(by=["Data", "N_Serie"], ascending=[False, True]),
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
            "🗓️ Presenze",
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
            if "filtro_data" in locals() and filtro_data != "Tutte le date":
                diario_coach = diario_coach[diario_coach["Data"] == filtro_data]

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
                            <strong>{row['Atleta'].capitalize()}</strong> · <code>{row['Data']}</code> · {row['Settimana']} · {row['Split']}<br/>
                            <small>Voto: <strong>{row['Voto Allenamento']}/10</strong> · Fatica: <strong>{row['Fatica']}/10</strong> · Stress: <strong>{row['Stress']}/10</strong> · Sonno: <strong>{row['Sonno']}/10</strong></small><br/>
                            <p style="margin:8px 0 0 0;">“{row['Note Coach']}”</p>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
        else:
            st.info("Nessun feedback di sessione inviato finora.")

    with tab_c2:
        st.markdown("#### Registro presenze atleti")
        with st.form("form_coach_presenza", clear_on_submit=True):
            atleti_iscritti = sorted(
                [
                    u
                    for u in df_utenti["Username"].unique().tolist()
                    if u and u not in COACH_USERS
                ]
            )
            if atleti_iscritti:
                cp1, cp2, cp3, cp4 = st.columns([2, 2, 1.5, 1.5])
                with cp1:
                    atleta_pr = st.selectbox("Atleta", atleti_iscritti)
                with cp2:
                    data_pr = st.date_input("Data", value=datetime.date.today())
                with cp3:
                    luogo_pr = st.selectbox(
                        "Modalità", ["Palestra", "Casa / Online", "Campo / Altro"]
                    )
                with cp4:
                    stato_pr = st.selectbox("Stato", ["Presente", "Assente", "Ritardo"])
                note_pr = st.text_input("Nota presenza (opzionale)")

                if st.form_submit_button(
                    "✅ Registra presenza per atleta", use_container_width=True
                ):
                    sett_pr = ricava_settimana_da_data(str(data_pr))
                    ora_ora = datetime.datetime.now().strftime("%H:%M")
                    nuova_pr = pd.DataFrame(
                        [
                            [
                                atleta_pr,
                                str(data_pr),
                                sett_pr,
                                ora_ora,
                                luogo_pr,
                                stato_pr,
                                note_pr.strip(),
                            ]
                        ],
                        columns=COLONNE_PRESENZE,
                    )
                    df_presenze = pd.concat(
                        [df_presenze, nuova_pr], ignore_index=True
                    )
                    df_presenze.to_csv(FILE_PRESENZE, index=False)
                    st.success(f"Presenza registrata per {atleta_pr} ({stato_pr}).")
                    st.rerun()
            else:
                st.info("Nessun atleta registrato al momento.")

        if not df_presenze.empty:
            pr_mostrate = df_presenze.copy()
            if "filtro_atleta" in locals() and filtro_atleta != "Tutti gli atleti":
                pr_mostrate = pr_mostrate[pr_mostrate["Atleta"] == filtro_atleta]
            if "filtro_sett" in locals() and filtro_sett != "Tutte le settimane":
                pr_mostrate = pr_mostrate[pr_mostrate["Settimana"] == filtro_sett]
            if "filtro_data" in locals() and filtro_data != "Tutte le date":
                pr_mostrate = pr_mostrate[pr_mostrate["Data"] == filtro_data]

            st.dataframe(
                pr_mostrate.sort_values(by=["Data", "Ora"], ascending=[False, False]),
                use_container_width=True,
                hide_index=True,
            )
        else:
            st.info("Nessuna presenza registrata finora.")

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
                atleti_gestibili[["Username", "Stato", "Scadenza"]],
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
    col_titolo, col_out = st.columns([5, 1])
    with col_titolo:
        st.subheader(f"🏋️ Area Atleta — {atleta.capitalize()}")
    with col_out:
        if st.button("Esci", use_container_width=True):
            st.session_state.utente_loggato = None
            st.rerun()

    tab_carichi, tab_sessione, tab_check, tab_presenze = st.tabs(
        [
            "➕ Registra Singole Serie",
            "🩺 Voto, Fatica, Stress & Note",
            "⚖️ Peso, Altezza & Digestione",
            "🗓️ Presenze",
        ]
    )

    # --- TAB 1: REGISTRAZIONE SINGOLE SERIE ---
    with tab_carichi:
        st.markdown("#### Inserisci ogni singola serie della sessione")

        top1, top2, top3 = st.columns([2, 2, 2])
        with top1:
            data = st.date_input("Giorno allenamento", value=datetime.date.today())
        with top2:
            settimana_auto = ricava_settimana_da_data(str(data))
            settimana_label = st.text_input(
                "Settimana / Blocco",
                value=settimana_auto,
                help="Calcolata in automatico dal calendario, modificabile (es. Settimana 1 - Accumulo)",
            )
        with top3:
            scelta_split = st.selectbox(
                "Split / Sessione",
                [
                    "Upper Body (Parte Alta)",
                    "Lower Body (Parte Bassa)",
                    "Full Body",
                    "Push (Spinta)",
                    "Pull (Tirata)",
                    "Legs (Gambe)",
                    "Altro Split (Personalizzato)",
                ],
            )

        split_personalizzato = ""
        if scelta_split == "Altro Split (Personalizzato)":
            split_personalizzato = st.text_input(
                "Scrivi il nome dello split personalizzato"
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
            & (df_dati["Esercizio"] == esercizio_corrente)
        ]
        prossima_serie = (
            int(serie_gia_fatte["N_Serie"].max()) + 1
            if not serie_gia_fatte.empty
            else 1
        )

        if not serie_gia_fatte.empty:
            st.caption(
                f"📌 Hai già registrato **{len(serie_gia_fatte)} serie** di *{esercizio_corrente}* il {data}. La prossima sarà la **Serie {prossima_serie}**."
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

            if st.form_submit_button("✅ Salva singola serie", use_container_width=True):
                split_finale = (
                    split_personalizzato.strip()
                    if scelta_split == "Altro Split (Personalizzato)"
                    else scelta_split
                )
                settimana_finale = (
                    settimana_label.strip() if settimana_label.strip() else settimana_auto
                )

                if esercizio_corrente and split_finale:
                    rm_stimato = calcola_1rm(peso, reps)
                    nuova_riga = pd.DataFrame(
                        [
                            [
                                atleta,
                                settimana_finale,
                                split_finale,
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
                    df_dati.to_csv(FILE_DATI, index=False)
                    st.success(
                        f"Serie {int(n_serie)} salvata! {esercizio_corrente}: {peso} kg × {reps} rip (1RM stimato: {rm_stimato} kg)"
                    )
                    st.rerun()
                else:
                    st.warning("Inserisci correttamente lo split e l'esercizio.")

        serie_del_giorno = df_dati[
            (df_dati["Atleta"] == atleta) & (df_dati["Data"] == str(data))
        ].copy()
        if not serie_del_giorno.empty:
            st.markdown(f"**📋 Serie registrate il {data}:**")
            st.dataframe(
                serie_del_giorno[
                    [
                        "Split",
                        "Esercizio",
                        "N_Serie",
                        "Peso (kg)",
                        "Ripetizioni",
                        "RPE / RIR",
                        "1RM Stimato (kg)",
                        "Note",
                    ]
                ].sort_values(by=["Esercizio", "N_Serie"]),
                use_container_width=True,
                hide_index=True,
            )

    # --- TAB 2: VOTO, FATICA, STRESS & NOTE COACH ---
    with tab_sessione:
        with st.form("feedback_sessione", clear_on_submit=True):
            st.markdown("#### Valutazione della singola sessione")

            s_col1, s_col2 = st.columns(2)
            with s_col1:
                data_sessione = st.date_input(
                    "Giorno della sessione", value=datetime.date.today()
                )
            with s_col2:
                split_sessione = st.selectbox(
                    "Split sessione",
                    [
                        "Upper Body (Parte Alta)",
                        "Lower Body (Parte Bassa)",
                        "Full Body",
                        "Push (Spinta)",
                        "Pull (Tirata)",
                        "Legs (Gambe)",
                        "Altro",
                    ],
                )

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
                sett_sess = ricava_settimana_da_data(str(data_sessione))
                nuovo_fb = pd.DataFrame(
                    [
                        [
                            atleta,
                            sett_sess,
                            str(data_sessione),
                            split_sessione,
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

    # --- TAB 3: PESO, ALTEZZA, FAME & PROBLEMI DIGESTIVI ---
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
                sett_check = ricava_settimana_da_data(str(data_check))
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

    # --- TAB 4: PRESENZE ATLETA ---
    with tab_presenze:
        st.markdown("#### Segna la tua presenza in allenamento")
        with st.form("form_presenza_atleta", clear_on_submit=True):
            pr1, pr2 = st.columns(2)
            with pr1:
                data_pres_atleta = st.date_input(
                    "Giorno presenza", value=datetime.date.today()
                )
            with pr2:
                luogo_pres_atleta = st.selectbox(
                    "Dove ti alleni oggi?",
                    ["Palestra", "Casa / Online", "Campo / Altro"],
                )
            note_pres_atleta = st.text_input("Note (es. orario previsto, arrivo in ritardo)")

            if st.form_submit_button(
                "✅ Conferma presenza", use_container_width=True
            ):
                sett_pr_at = ricava_settimana_da_data(str(data_pres_atleta))
                ora_pr_at = datetime.datetime.now().strftime("%H:%M")
                riga_pr = pd.DataFrame(
                    [
                        [
                            atleta,
                            str(data_pres_atleta),
                            sett_pr_at,
                            ora_pr_at,
                            luogo_pres_atleta,
                            "Presente",
                            note_pres_atleta.strip(),
                        ]
                    ],
                    columns=COLONNE_PRESENZE,
                )
                df_presenze = pd.concat([df_presenze, riga_pr], ignore_index=True)
                df_presenze.to_csv(FILE_PRESENZE, index=False)
                st.success("Presenza registrata!")
                st.rerun()

        mie_presenze = df_presenze[df_presenze["Atleta"] == atleta].copy()
        if not mie_presenze.empty:
            st.metric("Presenze registrate", len(mie_presenze))
            st.dataframe(
                mie_presenze.drop(columns=["Atleta"]).sort_values(
                    by=["Data", "Ora"], ascending=[False, False]
                ),
                use_container_width=True,
                hide_index=True,
            )

    # --- CALENDARIO SETTIMANALE & STORICO CARICHI ---
    st.divider()
    miei_dati = df_dati[df_dati["Atleta"] == atleta].copy()
    miei_diari = df_diario[df_diario["Atleta"] == atleta].copy()
    st.subheader("🗓️ Calendario Settimanale & Storico Sessioni")

    if not miei_dati.empty:
        f_s1, f_s2, f_s3, f_s4 = st.columns(4)
        with f_s1:
            settimane_disp = ["Tutte le settimane"] + sorted(
                [s for s in miei_dati["Settimana"].unique().tolist() if s],
                reverse=True,
            )
            scelta_sett = st.selectbox("Settimana", settimane_disp)
        with f_s2:
            base_date = (
                miei_dati[miei_dati["Settimana"] == scelta_sett]
                if scelta_sett != "Tutte le settimane"
                else miei_dati
            )
            date_disponibili = ["Tutti i giorni"] + sorted(
                [d for d in base_date["Data"].unique().tolist() if d], reverse=True
            )
            scelta_filtro_data = st.selectbox("Giorno", date_disponibili)
        with f_s3:
            split_disponibili = ["Tutti gli split"] + sorted(
                [s for s in base_date["Split"].unique().tolist() if s]
            )
            scelta_filtro_split = st.selectbox("Split", split_disponibili)
        with f_s4:
            esercizi_disponibili = ["Tutti gli esercizi"] + sorted(
                [e for e in base_date["Esercizio"].unique().tolist() if e]
            )
            scelta_es = st.selectbox("Esercizio", esercizi_disponibili)

        dati_mostrati = miei_dati.copy()
        if scelta_sett != "Tutte le settimane":
            dati_mostrati = dati_mostrati[dati_mostrati["Settimana"] == scelta_sett]
        if scelta_filtro_data != "Tutti i giorni":
            dati_mostrati = dati_mostrati[dati_mostrati["Data"] == scelta_filtro_data]
        if scelta_filtro_split != "Tutti gli split":
            dati_mostrati = dati_mostrati[dati_mostrati["Split"] == scelta_filtro_split]
        if scelta_es != "Tutti gli esercizi":
            dati_mostrati = dati_mostrati[dati_mostrati["Esercizio"] == scelta_es]

        volume_sel = (
            dati_mostrati["Peso (kg)"]
            * dati_mostrati["Serie"]
            * dati_mostrati["Ripetizioni"]
        ).sum()
        sessioni_sel = dati_mostrati["Data"].nunique()
        best_1rm_sel = (
            dati_mostrati["1RM Stimato (kg)"].max()
            if not dati_mostrati.empty
            else 0.0
        )

        k1, k2, k3, k4 = st.columns(4)
        with k1:
            st.metric("Giorni / sessioni", sessioni_sel)
        with k2:
            st.metric("Serie totali", len(dati_mostrati))
        with k3:
            st.metric("Volume sollevato", f"{volume_sel:,.0f} kg")
        with k4:
            st.metric("Miglior 1RM Stimato", f"{best_1rm_sel} kg")

        if scelta_filtro_data != "Tutti i giorni":
            fb_giorno = miei_diari[miei_diari["Data"] == scelta_filtro_data]
            if not fb_giorno.empty:
                ultima_fb = fb_giorno.iloc[-1]
                st.markdown(
                    f"""
                    <div class="rp-card">
                        <strong>Feedback sessione · {scelta_filtro_data} ({ultima_fb['Split']})</strong><br/>
                        Voto: <strong>{ultima_fb['Voto Allenamento']}/10</strong> ·
                        Fatica: <strong>{ultima_fb['Fatica']}/10</strong> ·
                        Stress: <strong>{ultima_fb['Stress']}/10</strong> ·
                        Sonno: <strong>{ultima_fb['Sonno']}/10</strong><br/>
                        <small>Note coach: {ultima_fb['Note Coach'] or 'Nessuna nota inserita'}</small>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

        if scelta_es != "Tutti gli esercizi" and len(dati_mostrati) > 1:
            andamento_es = (
                dati_mostrati.groupby("Data", as_index=True)["1RM Stimato (kg)"].max()
            )
            st.caption(f"Andamento miglior 1RM stimato — {scelta_es}")
            st.line_chart(andamento_es)

        st.dataframe(
            dati_mostrati[
                [
                    "Settimana",
                    "Data",
                    "Split",
                    "Esercizio",
                    "N_Serie",
                    "Peso (kg)",
                    "Ripetizioni",
                    "RPE / RIR",
                    "1RM Stimato (kg)",
                    "Note",
                ]
            ].sort_values(
                by=["Data", "Esercizio", "N_Serie"], ascending=[False, True, True]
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
            <strong>🐺 RP Coaching</strong><br/>
            <small>Sotto la guida del branco non esistono limiti, solo nuovi traguardi da conquistare: stringi i denti, spingi oltre ogni ostacolo e fai ruggire la tua forza ad ogni singola ripetizione.</small>
        </div>
        """,
        unsafe_allow_html=True,
    )
