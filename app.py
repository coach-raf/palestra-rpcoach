import hashlib
import os
import pandas as pd
import streamlit as st

FILE_UTENTI = "utenti.csv"
FILE_DATI = "carichi_atleti.csv"
FILE_DIARIO = "diario_sessioni.csv"

COLONNE_DATI = [
    "Atleta",
    "Split",
    "Esercizio",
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
    "Data",
    "Split",
    "Voto Allenamento",
    "Fatica",
    "Stress",
    "Sonno",
    "Note Coach",
]

COACH_USERS = {"coach", "admin", "coachrp"}

st.set_page_config(
    page_title="RP Coaching - Gestionale Palestra",
    page_icon="🐺",
    layout="centered",
)

st.markdown(
    """
    <style>
        .block-container {
            padding-top: 2rem;
            padding-bottom: 3rem;
            max-width: 820px;
        }
        .rp-hero {
            background: linear-gradient(135deg, #16181d 0%, #232730 100%);
            border: 1px solid rgba(255, 255, 255, 0.08);
            border-left: 4px solid #e11d48;
            border-radius: 14px;
            padding: 18px 20px;
            margin-bottom: 18px;
        }
        .rp-hero-title {
            font-size: 1.55rem;
            font-weight: 700;
            margin: 0;
            letter-spacing: -0.01em;
        }
        .rp-hero-sub {
            font-size: 0.92rem;
            opacity: 0.78;
            margin: 4px 0 0 0;
        }
        .rp-card {
            background: rgba(255, 255, 255, 0.02);
            border: 1px solid rgba(255, 255, 255, 0.08);
            border-radius: 12px;
            padding: 14px 16px;
            margin: 10px 0 14px 0;
        }
        div[data-testid="stMetric"] {
            background: rgba(255, 255, 255, 0.025);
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


def carica_utenti() -> pd.DataFrame:
    if os.path.exists(FILE_UTENTI):
        df = pd.read_csv(FILE_UTENTI, dtype=str).fillna("")
        for col in ["Username", "PinHash"]:
            if col not in df.columns:
                df[col] = ""
        df["Username"] = df["Username"].str.strip().str.lower()
        return df[["Username", "PinHash"]]
    return pd.DataFrame(columns=["Username", "PinHash"])


def carica_dati_carichi() -> pd.DataFrame:
    if os.path.exists(FILE_DATI):
        df = pd.read_csv(FILE_DATI)
    else:
        df = pd.DataFrame(columns=COLONNE_DATI)

    for col in COLONNE_DATI:
        if col not in df.columns:
            if col == "Split":
                df[col] = "Generico"
            elif col in ["Peso (kg)", "1RM Stimato (kg)"]:
                df[col] = 0.0
            elif col in ["Serie", "Ripetizioni"]:
                df[col] = 0
            else:
                df[col] = ""

    df["Atleta"] = df["Atleta"].fillna("").astype(str).str.strip().str.lower()
    df["Split"] = df["Split"].fillna("Generico").astype(str).str.strip()
    df.loc[df["Split"] == "", "Split"] = "Generico"
    df["Esercizio"] = df["Esercizio"].fillna("").astype(str).str.strip()
    df["RPE / RIR"] = df["RPE / RIR"].fillna("").astype(str)
    df["Data"] = df["Data"].fillna("").astype(str).str.strip()
    df["Note"] = df["Note"].fillna("").astype(str)

    df["Peso (kg)"] = pd.to_numeric(df["Peso (kg)"], errors="coerce").fillna(0.0)
    df["Serie"] = pd.to_numeric(df["Serie"], errors="coerce").fillna(0).astype(int)
    df["Ripetizioni"] = pd.to_numeric(df["Ripetizioni"], errors="coerce").fillna(0).astype(int)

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
    df["Split"] = df["Split"].fillna("Generico").astype(str).str.strip()
    for num_col in ["Voto Allenamento", "Fatica", "Stress", "Sonno"]:
        df[num_col] = pd.to_numeric(df[num_col], errors="coerce").fillna(0).astype(int)
    df["Note Coach"] = df["Note Coach"].fillna("").astype(str)

    return df[COLONNE_DIARIO]


df_utenti = carica_utenti()
df_dati = carica_dati_carichi()
df_diario = carica_diario()

if "utente_loggato" not in st.session_state:
    st.session_state.utente_loggato = None

st.markdown(
    """
    <div class="rp-hero">
        <p class="rp-hero-title">🐺 RP Coaching</p>
        <p class="rp-hero-sub">Gestionale sessioni, carichi, massimali stimati e feedback atleta-coach</p>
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
                if not utente.empty and utente.iloc[0]["PinHash"] == hash_pin(pin_in):
                    st.session_state.utente_loggato = user_in
                    st.rerun()
                else:
                    st.error("Nome utente o PIN errati.")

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
                        [[new_user, hash_pin(new_pin)]],
                        columns=["Username", "PinHash"],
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
        m1, m2, m3 = st.columns(3)
        with m1:
            st.metric("Atleti attivi", df_dati["Atleta"].nunique())
        with m2:
            st.metric("Record carichi", len(df_dati))
        with m3:
            st.metric("Esercizi tracciati", df_dati["Esercizio"].nunique())

        st.divider()
        f1, f2, f3, f4 = st.columns(4)
        with f1:
            lista_atleti = ["Tutti gli atleti"] + sorted(
                [a for a in df_dati["Atleta"].unique().tolist() if a]
            )
            filtro_atleta = st.selectbox("Atleta", lista_atleti)
        with f2:
            lista_date = ["Tutte le date"] + sorted(
                [d for d in df_dati["Data"].unique().tolist() if d], reverse=True
            )
            filtro_data = st.selectbox("Giorno", lista_date)
        with f3:
            lista_split = ["Tutti gli split"] + sorted(
                [s for s in df_dati["Split"].unique().tolist() if s]
            )
            filtro_split = st.selectbox("Split", lista_split)
        with f4:
            lista_es = ["Tutti gli esercizi"] + sorted(
                [e for e in df_dati["Esercizio"].unique().tolist() if e]
            )
            filtro_es = st.selectbox("Esercizio", lista_es)

        df_coach = df_dati.copy()
        if filtro_atleta != "Tutti gli atleti":
            df_coach = df_coach[df_coach["Atleta"] == filtro_atleta]
        if filtro_data != "Tutte le date":
            df_coach = df_coach[df_coach["Data"] == filtro_data]
        if filtro_split != "Tutti gli split":
            df_coach = df_coach[df_coach["Split"] == filtro_split]
        if filtro_es != "Tutti gli esercizi":
            df_coach = df_coach[df_coach["Esercizio"] == filtro_es]

        st.dataframe(
            df_coach.sort_values(by="Data", ascending=False),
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
    st.subheader("💬 Feedback Giornalieri & Note al Coach")
    if not df_diario.empty:
        diario_coach = df_diario.copy()
        if "filtro_atleta" in locals() and filtro_atleta != "Tutti gli atleti":
            diario_coach = diario_coach[diario_coach["Atleta"] == filtro_atleta]
        if "filtro_data" in locals() and filtro_data != "Tutte le date":
            diario_coach = diario_coach[diario_coach["Data"] == filtro_data]

        st.dataframe(
            diario_coach.sort_values(by="Data", ascending=False),
            use_container_width=True,
            hide_index=True,
        )

        note_attive = diario_coach[diario_coach["Note Coach"].str.strip() != ""]
        if not note_attive.empty:
            st.markdown("**Note lasciate dagli atleti:**")
            for _, row in note_attive.sort_values(by="Data", ascending=False).iterrows():
                st.markdown(
                    f"""
                    <div class="rp-card">
                        <strong>{row['Atleta'].capitalize()}</strong> · <code>{row['Data']}</code> · {row['Split']}<br/>
                        <small>Voto: <strong>{row['Voto Allenamento']}/10</strong> · Fatica: <strong>{row['Fatica']}/10</strong> · Stress: <strong>{row['Stress']}/10</strong> · Sonno: <strong>{row['Sonno']}/10</strong></small><br/>
                        <p style="margin:8px 0 0 0;">“{row['Note Coach']}”</p>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
    else:
        st.info("Nessun feedback di sessione o nota inviata finora.")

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

    lista_esercizi_estesa = [
        # --- PETTO ---
        "Panca Piana con Bilanciere",
        "Panca Inclinata con Bilanciere",
        "Panca Declinata con Bilanciere",
        "Panca Piana con Manubri",
        "Panca Inclinata con Manubri",
        "Croci ai Cavi",
        "Croci con Manubri",
        "Chest Press",
        "Pectoral Machine",
        "Dip alle Parallele (Petto)",
        "Piegamenti sulle Braccia (Push-up)",
        # --- DORSO ---
        "Trazioni alla Sbarra (Pull-up)",
        "Lat Machine Avanti",
        "Lat Machine Presa Inversa",
        "Rematore con Bilanciere",
        "Rematore con Manubrio",
        "Pulley Basso",
        "T-Bar Row",
        "Pulldown a Braccia Tese",
        "Chin-up",
        # --- GAMBE ---
        "Squat con Bilanciere",
        "Front Squat",
        "Leg Press 45°",
        "Hack Squat",
        "Affondi con Manubri",
        "Affondi in Camminata",
        "Bulgarian Split Squat",
        "Stacco da Terra (Conventional)",
        "Stacco Sumo",
        "Stacco Romeno (RDL)",
        "Leg Extension",
        "Leg Curl",
        "Hip Thrust",
        "Calf Raise in Piedi",
        "Calf Raise Seduto",
        # --- SPALLE ---
        "Military Press (Lento Avanti)",
        "Lento con Manubri da Seduto",
        "Arnold Press",
        "Alzate Laterali con Manubri",
        "Alzate Laterali ai Cavi",
        "Alzate Laterali 90° (Posteriori)",
        "Alzate Frontali",
        "Scrollate (Shrugs)",
        # --- BRACCIA ---
        "Curl con Bilanciere",
        "Curl con Manubri su Panca Inclinata",
        "Curl a Martello (Hammer Curl)",
        "Curl ai Cavi",
        "Curl Concentrato",
        "Panca Piana Presa Stretta",
        "French Press con Bilanciere EZ",
        "Pushdown ai Cavi per Tricipiti",
        "Estensioni Tricipiti Sopra la Testa",
        # --- CORE ---
        "Crunch Addominali",
        "Plank",
        "Leg Raise alla Sbarra",
        "Ab Wheel Rollout",
        "Russian Twist",
        # --- ALTRO ---
        "Altro (scrivi tu...)",
    ]

    tab_carichi, tab_sessione = st.tabs(
        ["➕ Registra Carichi", "🩺 Voto, Fatica, Stress & Note Coach"]
    )

    with tab_carichi:
        with st.form("nuovo_carico", clear_on_submit=True):
            st.markdown("#### Nuovo esercizio nella sessione")

            d_col1, d_col2 = st.columns(2)
            with d_col1:
                data = st.date_input("Giorno allenamento")
            with d_col2:
                scelta_split = st.selectbox(
                    "Split / Giorno",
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

            split_personalizzato = st.text_input(
                "Nome split personalizzato (se hai scelto 'Altro Split')"
            )
            scelta_esercizio = st.selectbox(
                "Esercizio", lista_esercizi_estesa
            )
            esercizio_personalizzato = st.text_input(
                "Nome esercizio personalizzato (se hai scelto 'Altro (scrivi tu...)')"
            )

            c1, c2, c3 = st.columns(3)
            with c1:
                peso = st.number_input("Peso (kg)", min_value=0.0, step=0.5)
            with c2:
                serie = st.number_input("Serie", min_value=1, step=1, value=3)
            with c3:
                reps = st.number_input("Ripetizioni", min_value=1, step=1, value=8)

            rpe = st.selectbox(
                "Sforzo percepito (RPE / RIR)",
                [
                    "RPE 10 (Cedimento totale)",
                    "RPE 9.5 (1 rip in riserva)",
                    "RPE 9 (2 rip in riserva)",
                    "RPE 8 (3 rip in riserva)",
                    "RPE 7 o inferiore (Molto facile)",
                ],
            )
            note = st.text_input("Note serie/esercizio (opzionale)")

            if st.form_submit_button("Salva carico", use_container_width=True):
                esercizio_finale = (
                    esercizio_personalizzato.strip()
                    if scelta_esercizio == "Altro (scrivi tu...)"
                    else scelta_esercizio
                )
                split_finale = (
                    split_personalizzato.strip()
                    if scelta_split == "Altro Split (Personalizzato)"
                    else scelta_split
                )

                if esercizio_finale and split_finale:
                    rm_stimato = calcola_1rm(peso, reps)
                    nuova_riga = pd.DataFrame(
                        [
                            [
                                atleta,
                                split_finale,
                                esercizio_finale,
                                float(peso),
                                int(serie),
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
                        f"Salvato! {esercizio_finale} · 1RM stimato: {rm_stimato} kg"
                    )
                    st.rerun()
                else:
                    st.warning("Inserisci sia lo split sia il nome dell'esercizio.")

    with tab_sessione:
        with st.form("feedback_sessione", clear_on_submit=True):
            st.markdown("#### Valutazione della singola sessione")

            s_col1, s_col2 = st.columns(2)
            with s_col1:
                data_sessione = st.date_input("Giorno della sessione")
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
                "Note per il coach (sensazioni, eventuali fastidi, domande)",
                height=90,
            )

            if st.form_submit_button("Salva feedback sessione", use_container_width=True):
                nuovo_fb = pd.DataFrame(
                    [
                        [
                            atleta,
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
                st.success("Feedback della sessione salvato!")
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

    st.divider()
    miei_dati = df_dati[df_dati["Atleta"] == atleta].copy()
    miei_diari = df_diario[df_diario["Atleta"] == atleta].copy()
    st.subheader("📈 Storico carichi per giorno")

    if not miei_dati.empty:
        f_s1, f_s2, f_s3 = st.columns(3)
        with f_s1:
            date_disponibili = ["Tutti i giorni"] + sorted(
                [d for d in miei_dati["Data"].unique().tolist() if d], reverse=True
            )
            scelta_filtro_data = st.selectbox("Seleziona giorno", date_disponibili)
        with f_s2:
            split_disponibili = ["Tutti gli split"] + sorted(
                [s for s in miei_dati["Split"].unique().tolist() if s]
            )
            scelta_filtro_split = st.selectbox("Filtra split", split_disponibili)
        with f_s3:
            esercizi_disponibili = ["Tutti gli esercizi"] + sorted(
                [e for e in miei_dati["Esercizio"].unique().tolist() if e]
            )
            scelta_es = st.selectbox("Filtra esercizio", esercizi_disponibili)

        dati_mostrati = miei_dati.copy()
        if scelta_filtro_data != "Tutti i giorni":
            dati_mostrati = dati_mostrati[dati_mostrati["Data"] == scelta_filtro_data]
        if scelta_filtro_split != "Tutti gli split":
            dati_mostrati = dati_mostrati[dati_mostrati["Split"] == scelta_filtro_split]
        if scelta_es != "Tutti gli esercizi":
            dati_mostrati = dati_mostrati[dati_mostrati["Esercizio"] == scelta_es]

        if scelta_filtro_data != "Tutti i giorni":
            volume_giorno = (
                dati_mostrati["Peso (kg)"]
                * dati_mostrati["Serie"]
                * dati_mostrati["Ripetizioni"]
            ).sum()
            best_1rm_giorno = dati_mostrati["1RM Stimato (kg)"].max()

            k1, k2, k3 = st.columns(3)
            with k1:
                st.metric("Esercizi / righe", len(dati_mostrati))
            with k2:
                st.metric("Volume giorno", f"{volume_giorno:,.0f} kg")
            with k3:
                st.metric("Miglior 1RM giorno", f"{best_1rm_giorno} kg")

            fb_giorno = miei_diari[miei_diari["Data"] == scelta_filtro_data]
            if not fb_giorno.empty:
                ultima_fb = fb_giorno.iloc[-1]
                st.markdown(
                    f"""
                    <div class="rp-card">
                        <strong>Feedback sessione · {scelta_filtro_data}</strong><br/>
                        Voto: <strong>{ultima_fb['Voto Allenamento']}/10</strong> ·
                        Fatica: <strong>{ultima_fb['Fatica']}/10</strong> ·
                        Stress: <strong>{ultima_fb['Stress']}/10</strong> ·
                        Sonno: <strong>{ultima_fb['Sonno']}/10</strong><br/>
                        <small>Note coach: {ultima_fb['Note Coach'] or 'Nessuna nota inserita'}</small>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
        else:
            col_m1, col_m2 = st.columns(2)
            with col_m1:
                st.metric("Record registrati", len(miei_dati))
            with col_m2:
                max_overall_1rm = miei_dati["1RM Stimato (kg)"].max()
                st.metric("Miglior 1RM Stimato", f"{max_overall_1rm} kg")

        if scelta_es != "Tutti gli esercizi" and len(dati_mostrati) > 1:
            st.line_chart(dati_mostrati.set_index("Data")["Peso (kg)"])

        st.dataframe(
            dati_mostrati.drop(columns=["Atleta"]).sort_values(
                by="Data", ascending=False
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
                label="📥 Scarica i tuoi dati (CSV)",
                data=csv_atleta,
                file_name=f"storico_allenamento_{atleta}.csv",
                mime="text/csv",
                use_container_width=True,
            )
        with act2:
            if st.button("🗑️ Elimina ultimo inserimento", use_container_width=True):
                ultimo_indice = miei_dati.index[-1]
                df_dati = df_dati.drop(ultimo_indice)
                df_dati.to_csv(FILE_DATI, index=False)
                st.rerun()
    else:
        st.info("Non hai ancora registrato nessun carico. Inizia usando il modulo qui sopra.")

    st.markdown(
        """
        <div class="rp-card">
            <strong>🐺 RP Coaching</strong><br/>
            <small>Sotto la guida del branco non esistono limiti, solo nuovi traguardi da conquistare: stringi i denti, spingi oltre ogni ostacolo e fai ruggire la tua forza ad ogni singola ripetizione.</small>
        </div>
        """,
        unsafe_allow_html=True,
    )
