import streamlit as st
import pandas as pd
import hashlib
import os

FILE_UTENTI = "utenti.csv"
FILE_DATI = "carichi_atleti.csv"

# Configurazione della pagina con il brand RP Coaching e icona lupo
st.set_page_config(page_title="RP Coaching - Gestionale Carichi", page_icon="🐺", layout="centered")

# Funzione per criptare il PIN
def hash_pin(pin):
    return hashlib.sha256(pin.encode()).hexdigest()

# Caricamento o creazione file utenti
if os.path.exists(FILE_UTENTI):
    df_utenti = pd.read_csv(FILE_UTENTI, dtype=str)
else:
    df_utenti = pd.DataFrame(columns=["Username", "PinHash"])

# Caricamento o creazione file carichi (aggiunta colonna Split)
if os.path.exists(FILE_DATI):
    df_dati = pd.read_csv(FILE_DATI)
    if "Split" not in df_dati.columns:
        df_dati["Split"] = "Generico"
else:
    df_dati = pd.DataFrame(columns=["Atleta", "Split", "Esercizio", "Peso (kg)", "Serie", "Ripetizioni", "RPE / RIR", "1RM Stimato (kg)", "Data", "Note"])

# Gestione stato login
if "utente_loggato" not in st.session_state:
    st.session_state.utente_loggato = None

# Intestazione personalizzata con logo del lupo
st.title("🐺 RP Coaching - Gestionale Palestra")
st.markdown("---")

# --- SCHERMATA DI ACCESSO / REGISTRAZIONE ---
if st.session_state.utente_loggato is None:
    tab_login, tab_reg = st.tabs(["Accedi", "Registrati"])

    with tab_login:
        with st.form("form_login"):
            st.subheader("Accedi alla tua area")
            user_in = st.text_input("Nome Utente").strip().lower()
            pin_in = st.text_input("PIN personale", type="password")
            if st.form_submit_button("Entra"):
                utente = df_utenti[df_utenti["Username"] == user_in]
                if not utente.empty and utente.iloc[0]["PinHash"] == hash_pin(pin_in):
                    st.session_state.utente_loggato = user_in
                    st.rerun()
                else:
                    st.error("Nome utente o PIN errati.")

    with tab_reg:
        with st.form("form_reg"):
            st.subheader("Crea il tuo account")
            new_user = st.text_input("Scegli un Nome Utente (usa 'coach' per l'area admin)").strip().lower()
            new_pin = st.text_input("Scegli un PIN", type="password")
            conf_pin = st.text_input("Conferma PIN", type="password")
            if st.form_submit_button("Crea Account"):
                if not new_user or not new_pin:
                    st.warning("Compila tutti i campi.")
                elif new_pin != conf_pin:
                    st.error("I due PIN non coincidono.")
                elif new_user in df_utenti["Username"].values:
                    st.error("Questo nome utente è già occupato.")
                else:
                    nuovo_ut = pd.DataFrame([[new_user, hash_pin(new_pin)]], columns=["Username", "PinHash"])
                    df_utenti = pd.concat([df_utenti, nuovo_ut], ignore_index=True)
                    df_utenti.to_csv(FILE_UTENTI, index=False)
                    st.success("Account creato! Ora puoi accedere dalla scheda 'Accedi'.")

# --- LAVAGNA DEL COACH (ADMIN) ---
elif st.session_state.utente_loggato in ["coach", "admin"]:
    col_titolo, col_out = st.columns([4, 1])
    with col_titolo:
        st.subheader("🐺 Lavagna Coach RP - Panoramica Atleti")
    with col_out:
        if st.button("Esci"):
            st.session_state.utente_loggato = None
            st.rerun()

    if not df_dati.empty:
        m1, m2, m3 = st.columns(3)
        with m1:
            st.metric("Atleti attivi", df_dati["Atleta"].nunique())
        with m2:
            st.metric("Sessioni totali", len(df_dati))
        with m3:
            st.metric("Esercizi tracciati", df_dati["Esercizio"].nunique())

        st.divider()

        f1, f2, f3 = st.columns(3)
        with f1:
            lista_atleti = ["Tutti gli atleti"] + sorted(df_dati["Atleta"].unique().tolist())
            filtro_atleta = st.selectbox("Filtra Atleta:", lista_atleti)
        with f2:
            lista_split = ["Tutti i giorni"] + sorted(df_dati["Split"].unique().tolist())
            filtro_split = st.selectbox("Filtra Giorno/Split:", lista_split)
        with f3:
            lista_es = ["Tutti gli esercizi"] + sorted(df_dati["Esercizio"].unique().tolist())
            filtro_es = st.selectbox("Filtra Esercizio:", lista_es)

        df_coach = df_dati.copy()
        if filtro_atleta != "Tutti gli atleti":
            df_coach = df_coach[df_coach["Atleta"] == filtro_atleta]
        if filtro_split != "Tutti i giorni":
            df_coach = df_coach[df_coach["Split"] == filtro_split]
        if filtro_es != "Tutti gli esercizi":
            df_coach = df_coach[df_coach["Esercizio"] == filtro_es]

        st.dataframe(df_coach.sort_values(by="Data", ascending=False), use_container_width=True)

        csv_completo = df_coach.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📥 Scarica Registro Coach (CSV)",
            data=csv_completo,
            file_name="registro_completo_rp_coaching.csv",
            mime="text/csv",
        )
    else:
        st.info("Nessun dato registrato dagli atleti finora.")

# --- AREA PERSONALE DELL'ATLETA ---
else:
    atleta = st.session_state.utente_loggato
    col_titolo, col_out = st.columns([4, 1])
    with col_titolo:
        st.subheader(f"🐺 Area Personale: {atleta.capitalize()}")
    with col_out:
        if st.button("Esci"):
            st.session_state.utente_loggato = None
            st.rerun()

    # Libreria esercizi estesa
    lista_esercizi_estesa = [
        # --- PETTO ---
        "Panca Piana con Bilanciere", "Panca Inclinata con Bilanciere", "Panca Declinata con Bilanciere",
        "Panca Piana con Manubri", "Panca Inclinata con Manubri", "Croci ai Cavi", "Croci con Manubri",
        "Chest Press", "Pectoral Machine", "Dip alle Parallele (Petto)", "Piegamenti sulle Braccia (Push-up)",
        # --- DORSO ---
        "Trazioni alla Sbarra (Pull-up)", "Lat Machine Avanti", "Lat Machine Presa Inversa",
        "Rematore con Bilanciere", "Rematore con Manubrio", "Pulley Basso", "T-Bar Row",
        "Pulldown a Braccia Tese", "Chin-up",
        # --- GAMBE ---
        "Squat con Bilanciere", "Front Squat", "Leg Press 45°", "Hack Squat",
        "Affondi con Manubri", "Affondi in Camminata", "Bulgarian Split Squat",
        "Stacco da Terra (Conventional)", "Stacco Sumo", "Stacco Romeno (RDL)",
        "Leg Extension", "Leg Curl", "Hip Thrust", "Calf Raise in Piedi", "Calf Raise Seduto",
        # --- SPALLE ---
        "Military Press (Lento Avanti)", "Lento con Manubri da Seduto", "Arnold Press",
        "Alzate Laterali con Manubri", "Alzate Laterali ai Cavi", "Alzate Laterali 90° (Posteriori)",
        "Alzate Frontali", "Scrollate (Shrugs)",
        # --- BRACCIA ---
        "Curl con Bilanciere", "Curl con Manubri su Panca Inclinata", "Curl a Martello (Hammer Curl)",
        "Curl ai Cavi", "Curl Concentrato", "Panca Piana Presa Stretta",
        "French Press con Bilanciere EZ", "Pushdown ai Cavi per Tricipiti", "Estensioni Tricipiti Sopra la Testa",
        # --- CORE ---
        "Crunch Addominali", "Plank", "Leg Raise alla Sbarra", "Ab Wheel Rollout", "Russian Twist",
        # --- ALTRO ---
        "Altro (scrivi tu...)"
    ]

    with st.form("nuovo_carico", clear_on_submit=True):
        st.write("**📝 Registra un nuovo esercizio**")
        
        scelta_split = st.selectbox("Seleziona Giorno / Split", [
            "Upper Body (Parte Alta)", 
            "Lower Body (Parte Bassa)", 
            "Full Body", 
            "Push (Spinta)", 
            "Pull (Tirata)", 
            "Legs (Gambe)", 
            "Altro Split (Personalizzato)"
        ])
        
        if scelta_split == "Altro Split (Personalizzato)":
            split_personalizzato = st.text_input("Scrivi il nome del tuo giorno/split (es. Petto-Bicipiti)")
        else:
            split_personalizzato = scelta_split

        scelta_esercizio = st.selectbox("Seleziona Esercizio dalla Libreria", lista_esercizi_estesa)
        
        if scelta_esercizio == "Altro (scrivi tu...)":
            esercizio_personalizzato = st.text_input("Scrivi il nome del tuo esercizio personalizzato")
        else:
            esercizio_personalizzato = ""
        
        c1, c2, c3 = st.columns(3)
        with c1:
            peso = st.number_input("Peso (kg)", min_value=0.0, step=0.5)
        with c2:
            serie = st.number_input("Serie", min_value=1, step=1, value=3)
        with c3:
            reps = st.number_input("Ripetizioni", min_value=1, step=1, value=8)
            
        rpe = st.selectbox("Intensità / Sforzo percepito (RPE o RIR)", [
            "RPE 10 (Cedimento totale)", 
            "RPE 9.5 (1 rip in riserva)", 
            "RPE 9 (2 rip in riserva)", 
            "RPE 8 (3 rip in riserva)", 
            "RPE 7 o inferiore (Molto facile)"
        ])
            
        data = st.date_input("Data allenamento")
        note = st.text_input("Note opzionali (es. fermo al petto, sensazioni)")
        
        if st.form_submit_button("Salva carico"):
            if scelta_esercizio == "Altro (scrivi tu...)":
                esercizio_finale = esercizio_personalizzato.strip()
            else:
                esercizio_finale = scelta_esercizio
                
            split_finale = split_personalizzato if scelta_split == "Altro Split (Personalizzato)" else scelta_split
                
            if esercizio_finale and split_finale.strip():
                rm_stimato = round(peso * (1 + reps / 30), 1)
                nuova_riga = pd.DataFrame(
                    [[atleta, split_finale.strip(), esercizio_finale, peso, serie, reps, rpe, rm_stimato, str(data), note]],
                    columns=["Atleta", "Split", "Esercizio", "Peso (kg)", "Serie", "Ripetizioni", "RPE / RIR", "1RM Stimato (kg)", "Data", "Note"]
                )
                df_dati = pd.concat([df_dati, nuova_riga], ignore_index=True)
                df_dati.to_csv(FILE_DATI, index=False)
                st.success(f"🔥 Salvato con successo! Massimale stimato (1RM): {rm_stimato} kg")
                st.rerun()
            else:
                st.warning("Assicurati di aver inserito correttamente il nome dell'esercizio e dello split.")

    st.divider()

    miei_dati = df_dati[df_dati["Atleta"] == atleta].copy()

    st.subheader("📊 I tuoi progressi e storico")
    if not miei_dati.empty:
        col_m1, col_m2 = st.columns(2)
        with col_m1:
            st.metric("Sessioni registrate", len(miei_dati))
        with col_m2:
            max_overall_1rm = miei_dati["1RM Stimato (kg)"].max()
            st.metric("Miglior 1RM Stimato", f"{max_overall_1rm} kg")

        f_s1, f_s2 = st.columns(2)
        with f_s1:
            split_disponibili = ["Tutti"] + sorted(miei_dati["Split"].unique().tolist())
            scelta_filtro_split = st.selectbox("Filtra per Split / Giorno:", split_disponibili)
        with f_s2:
            esercizi_disponibili = ["Tutti"] + sorted(miei_dati["Esercizio"].unique().tolist())
            scelta_es = st.selectbox("Filtra per Esercizio:", esercizi_disponibili)

        dati_mostrati = miei_dati.copy()
        if scelta_filtro_split != "Tutti":
            dati_mostrati = dati_mostrati[dati_mostrati["Split"] == scelta_filtro_split]
        if scelta_es != "Tutti":
            dati_mostrati = dati_mostrati[dati_mostrati["Esercizio"] == scelta_es]
            if len(dati_mostrati) > 1:
                st.line_chart(dati_mostrati.set_index("Data")["Peso (kg)"])

        st.dataframe(dati_mostrati.drop(columns=["Atleta"]), use_container_width=True)

        csv_atleta = miei_dati.drop(columns=["Atleta"]).to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📥 Scarica i tuoi dati (CSV)",
            data=csv_atleta,
            file_name=f"storico_allenamento_{atleta}.csv",
            mime="text/csv",
        )

        if st.button("Elimina il mio ultimo inserimento"):
            ultimo_indice = miei_dati.index[-1]
            df_dati = df_dati.drop(ultimo_indice)
            df_dati.to_csv(FILE_DATI, index=False)
            st.rerun()
    else:
        st.info("Non hai ancora registrato nessun carico. Inizia usando il modulo qui sopra!")

    # --- FRASE MOTIVAZIONALE IN STILE RP ---
    st.markdown("---")
    st.info("🐺 **RP Coaching Motivation:** Sotto la guida del branco non esistono limiti, solo nuovi traguardi da conquistare: stringi i denti, spingi oltre ogni ostacolo e fai ruggire la tua forza ad ogni singola ripetizione.")
