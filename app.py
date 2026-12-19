
def _rp_ath_sec_0():
    global df_dati
    st.markdown("#### Inserimento rapido e qualitativo delle serie")

    top1, top2 = st.columns([2, 3])
    with top1:
        data = st.date_input(
            "Giorno allenamento",
            value=datetime.date.today(),
            key=f"data_allenamento_serie_{atleta}",
        )
    _msg_serie_key = f"__last_serie_msg_{atleta}"
    if st.session_state.get(_msg_serie_key):
        st.success(st.session_state.pop(_msg_serie_key))
    _df_ath_sess = (
        df_dati[df_dati["Atleta"] == atleta]
        if not df_dati.empty
        else pd.DataFrame(columns=COLONNE_DATI)
    )
    _sess_sugg, _sess_idx = suggerisci_sessione_successiva(
        _df_ath_sess, str(data), giorni_sett_attuale, opzioni_sessioni
    )
    with top2:
        scelta_sessione = st.selectbox("Sessione", opzioni_sessioni, index=_sess_idx, key="wf_sessione_3330")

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
        f"🗓️ **{settimana_calcolata}** · Sessione: **{sessione_corrente or '—'}**"
    )

    _es_scheda_ath = []
    if "df_scheda" in globals() and isinstance(df_scheda, pd.DataFrame) and not df_scheda.empty and "Esercizio" in df_scheda.columns:
        _sub_sch_a = df_scheda[df_scheda["Atleta"].astype(str).str.strip().str.lower() == str(atleta).strip().lower()] if "Atleta" in df_scheda.columns else df_scheda
        _es_scheda_ath = [str(x).strip() for x in _sub_sch_a["Esercizio"].dropna().tolist() if str(x).strip()]
    _pool_esercizi_ui = list(dict.fromkeys(_es_scheda_ath + list(LISTA_ESERCIZI_ESTESA)))

    c_ricerca, c_es = st.columns([1.4, 2.6])
    with c_ricerca:
        filtro_es_testo = " ".join(
            st.text_input(
                "🔍 Filtra esercizio",
                placeholder="es. leg press, panca...",
                key=f"flt_es_{atleta}",
            ).strip().lower().split()
        )

    esercizi_filtrati = [
        e
        for e in _pool_esercizi_ui
        if not filtro_es_testo
        or all(tok in " ".join(e.lower().split()) for tok in filtro_es_testo.split())
        or e == "Altro (scrivi tu...)"
    ]
    if not esercizi_filtrati:
        esercizi_filtrati = ["Altro (scrivi tu...)"]

    with c_es:
        scelta_esercizio = st.selectbox("Esercizio", esercizi_filtrati, key="wf_esercizio_3367")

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

    storico_es = df_dati[
        (df_dati["Atleta"] == atleta) & (df_dati["Esercizio"] == esercizio_corrente)
    ].sort_values(by=["Data", "N_Serie"])

    serie_gia_fatte = storico_es[
        (storico_es["Data"] == str(data))
        & (storico_es["Sessione"] == sessione_corrente)
    ]
    prossima_serie = (
        int(serie_gia_fatte["N_Serie"].max()) + 1
        if not serie_gia_fatte.empty
        else 1
    )

    if not storico_es.empty:
        ultima_es = storico_es.iloc[-1]
        peso_suggerito = float(ultima_es["Peso (kg)"])
        reps_suggerite = (
            int(ultima_es["Ripetizioni"]) if int(ultima_es["Ripetizioni"]) > 0 else 8
        )
        rpe_suggerito = str(ultima_es["RPE / RIR"])
        st.info(
            f"💡 Ultimo riferimento su **{esercizio_corrente}** ({ultima_es['Data']}): "
            f"**{peso_suggerito} kg × {reps_suggerite} rip** ({rpe_suggerito} · 1RM ~{ultima_es['1RM Stimato (kg)']} kg)"
        )
    else:
        peso_suggerito = 20.0
        reps_suggerite = 8
        rpe_suggerito = OPZIONI_RPE[2]

    rpe_idx = OPZIONI_RPE.index(rpe_suggerito) if rpe_suggerito in OPZIONI_RPE else 2

    serie_oggi_atleta = df_dati[
        (df_dati["Atleta"] == atleta) & (df_dati["Data"] == str(data))
    ]
    if not serie_oggi_atleta.empty:
        ultima_oggi = serie_oggi_atleta.iloc[-1]
        if st.button(
            f"⚡ Copia ultima serie ({ultima_oggi['Esercizio']}: {ultima_oggi['Peso (kg)']} kg × {ultima_oggi['Ripetizioni']} rip)",
            key="btn_copia_ultima_serie",
            use_container_width=True,
        ):
            es_copia = str(ultima_oggi["Esercizio"])
            sess_copia = str(ultima_oggi["Sessione"])
            sett_copia = calcola_settimana_atleta(
                str(data), giorni_sett_attuale, date_atleta_lista + [str(data)]
            )
            _s_nser = pd.to_numeric(
                df_dati[
                    (df_dati["Atleta"] == atleta)
                    & (df_dati["Data"] == str(data))
                    & (df_dati["Sessione"] == sess_copia)
                    & (df_dati["Esercizio"] == es_copia)
                ]["N_Serie"],
                errors="coerce",
            ).dropna()
            n_ser_copia = int(_s_nser.max()) + 1 if not _s_nser.empty else 1
            peso_c = float(ultima_oggi["Peso (kg)"])
            reps_c = int(ultima_oggi["Ripetizioni"])
            riga_copiata = pd.DataFrame(
                [
                    [
                        atleta,
                        sett_copia,
                        sess_copia,
                        es_copia,
                        n_ser_copia,
                        peso_c,
                        1,
                        reps_c,
                        str(ultima_oggi["RPE / RIR"]),
                        calcola_1rm(peso_c, reps_c),
                        str(data),
                        str(ultima_oggi["Note"]),
                    ]
                ],
                columns=COLONNE_DATI,
            )
            df_dati = pd.concat([df_dati, riga_copiata], ignore_index=True)
            salva_csv_sicuro(df_dati, FILE_DATI)
            st.success(f"Copiata Serie {n_ser_copia} di {es_copia}!")
            st.rerun()

    _form_sig = f"{atleta}_{esercizio_corrente}_{sessione_corrente}_{prossima_serie}_{round(float(peso_suggerito), 2)}_{int(reps_suggerite)}"
    with st.form("form_singola_serie", clear_on_submit=True):
        s1, s2, s3, s4 = st.columns([1.1, 1.3, 1.3, 2.3])
        with s1:
            n_serie = st.number_input(
                "Serie n°", min_value=1, step=1, value=int(prossima_serie), key=f"num_serie_{_form_sig}"
            )
        with s2:
            peso = st.number_input(
                "Peso (kg)", min_value=0.0, step=0.5, value=float(peso_suggerito), key=f"num_peso_{_form_sig}"
            )
        with s3:
            reps = st.number_input(
                "Ripetizioni", min_value=1, step=1, value=int(reps_suggerite), key=f"num_reps_{_form_sig}"
            )
        with s4:
            rpe = st.selectbox("RPE / RIR", OPZIONI_RPE, index=rpe_idx, key=f"sel_rpe_{_form_sig}")

        note = st.text_input(
            "Nota qualitativa (es. controllo eccentrica 3'', fermo al petto, ultimo set tirato)",
            key=f"txt_note_{_form_sig}",
        )

        if st.form_submit_button("✅ Salva serie", use_container_width=True):
            _es_clean = str(esercizio_corrente).strip()
            _sess_clean = str(sessione_corrente).strip()
            if _es_clean and _sess_clean:
                _peso_val = float(peso)
                _reps_val = int(reps)
                _nser_val = int(n_serie)
                _data_str = str(data)
                _date_pool = sorted(
                    set(
                        [str(d) for d in _df_ath_sess["Data"].dropna().tolist() if str(d)]
                        + [_data_str]
                    )
                )
                _sett_val = calcola_settimana_atleta(_data_str, giorni_sett_attuale, _date_pool)
                rm_stimato = calcola_1rm(_peso_val, _reps_val)
                tonnellaggio_serie = round(_peso_val * _reps_val, 1)
                nuova_riga = pd.DataFrame(
                    [
                        [
                            atleta,
                            _sett_val,
                            _sess_clean,
                            _es_clean,
                            _nser_val,
                            _peso_val,
                            1,
                            _reps_val,
                            rpe,
                            rm_stimato,
                            _data_str,
                            note.strip(),
                        ]
                    ],
                    columns=COLONNE_DATI,
                )
                nuova_riga["Atleta"] = str(atleta).strip().lower()
                df_dati = pd.concat([df_dati, nuova_riga], ignore_index=True)
                salva_csv_sicuro(df_dati, FILE_DATI)
                st.session_state[_msg_serie_key] = (
                    f"Serie {_nser_val} salvata · {_es_clean}: {_peso_val:g} kg × {_reps_val} rip "
                    f"({_sett_val} · Volume serie: {tonnellaggio_serie:g} kg · 1RM stimato: {rm_stimato} kg)"
                )
                st.rerun()
            else:
                st.warning("Inserisci correttamente la sessione e l'esercizio.")

    if not serie_oggi_atleta.empty:
        st.markdown(f"**📋 Riepilogo ordinato del {data}:**")
        render_allenamento_leggibile(
            serie_oggi_atleta,
            df_diario[df_diario["Atleta"] == atleta],
            df_scheda[df_scheda["Atleta"].astype(str).str.strip().str.lower() == str(atleta).strip().lower()],
            consenti_modifica=True,
            df_dati_full=df_dati,
            df_diario_full=df_diario,
            df_profilo_full=df_profilo,
            giorni_sett_atleta=giorni_sett_attuale,
            scope_key="oggi",
        )

    st.divider()
    st.markdown("#### 📅 Sessioni per data (vista compatta)")
    _df_ath_hist = (
        df_dati[df_dati["Atleta"].astype(str).str.strip().str.lower() == str(atleta).strip().lower()].copy()
        if not df_dati.empty
        else pd.DataFrame(columns=COLONNE_DATI)
    )
    if _df_ath_hist.empty:
        st.caption("Nessuna sessione registrata finora per questo atleta.")
    else:
        _df_ath_hist["_dt_parsed"] = pd.to_datetime(_df_ath_hist["Data"], errors="coerce")
        _valid_dates = sorted(_df_ath_hist["_dt_parsed"].dropna().dt.date.unique(), reverse=True)
        _default_cal_date = _valid_dates[0] if _valid_dates else data
        _c_cal1, _c_cal2 = st.columns([1.4, 2.6])
        with _c_cal1:
            _data_cal = st.date_input("Seleziona data sessione", value=_default_cal_date, key=f"cal_sessioni_{atleta}")
        _recent_str = ", ".join(str(d) for d in _valid_dates[:6])
        with _c_cal2:
            st.caption(f"Date allenate recenti ({len(_valid_dates)} totali): **{_recent_str or '—'}**")
        _df_giorno_sel = _df_ath_hist[_df_ath_hist["_dt_parsed"].dt.date == _data_cal].copy()
        if _df_giorno_sel.empty:
            st.info(f"Nessuna serie registrata per il {_data_cal}. Seleziona un'altra data dal calendario.")
        else:
            _df_giorno_sel["_p_num"] = pd.to_numeric(_df_giorno_sel["Peso (kg)"].astype("string").str.replace(",", ".", regex=False).str.strip(), errors="coerce").fillna(0.0)
            _df_giorno_sel["_r_num"] = pd.to_numeric(_df_giorno_sel["Ripetizioni"].astype("string").str.replace(",", ".", regex=False).str.strip(), errors="coerce").fillna(0.0)
            _df_giorno_sel["_vol_num"] = _df_giorno_sel["_p_num"] * _df_giorno_sel["_r_num"]
            for (_sett_g, _sess_g), _grp_s in _df_giorno_sel.groupby(["Settimana", "Sessione"], dropna=False, sort=False):
                _n_es_s = _grp_s["Esercizio"].nunique()
                _n_ser_s = len(_grp_s)
                _vol_s = float(_grp_s["_vol_num"].sum())
                _hdr_s = f"🗓️ {_data_cal} · {_sett_g} · {_sess_g} — {_n_es_s} es. · {_n_ser_s} serie · Vol {_vol_s:,.0f} kg"
                with st.expander(_hdr_s, expanded=True):
                    for _es_g, _grp_eg in _grp_s.groupby("Esercizio", sort=False):
                        _max_p_g = float(_grp_eg["_p_num"].max())
                        _max_r_g = int(_grp_eg["_r_num"].max())
                        _vol_eg = float(_grp_eg["_vol_num"].sum())
                        _chip_items = []
                        for _, _r in _grp_eg.iterrows():
                            _ns_raw = pd.to_numeric(str(_r.get("N_Serie", 0) or "0").replace(",", ".").strip(), errors="coerce")
                            _ns_v = int(float(_ns_raw)) if pd.notna(_ns_raw) else 0
                            _chip_items.append(f"S{_ns_v}: {float(_r['_p_num']):g}kg×{int(_r['_r_num'])}")
                        st.markdown(f"- **{_es_g}** (`Max {_max_p_g:g} kg × {_max_r_g} rip` · `Vol {_vol_eg:,.0f} kg`): " + " | ".join(_chip_items))

    st.divider()
    st.markdown("#### 📈 Progressione carichi & performance per esercizio")
    if _df_ath_hist.empty:
        st.caption("Carica almeno due sedute o serie per visualizzare la progressione per esercizio.")
    else:
        _df_prog = _df_ath_hist.copy()
        _df_prog["_p_num"] = pd.to_numeric(_df_prog["Peso (kg)"].astype("string").str.replace(",", ".", regex=False).str.strip(), errors="coerce").fillna(0.0)
        _df_prog["_r_num"] = pd.to_numeric(_df_prog["Ripetizioni"].astype("string").str.replace(",", ".", regex=False).str.strip(), errors="coerce").fillna(0.0)
        _1rm_col = _df_prog["1RM Stimato (kg)"] if "1RM Stimato (kg)" in _df_prog.columns else pd.Series(0.0, index=_df_prog.index)
        _df_prog["_1rm_num"] = pd.to_numeric(_1rm_col.astype("string").str.replace(",", ".", regex=False).str.strip(), errors="coerce").fillna(0.0)
        _df_prog = _df_prog.sort_values(by=["_dt_parsed", "Settimana", "N_Serie"], na_position="last")
        _prog_rows = []
        _prog_details = []
        for _es_name, _g_es in _df_prog.groupby("Esercizio", sort=False):
            _pesi_val = _g_es[_g_es["_p_num"] > 0]["_p_num"]
            if _pesi_val.empty:
                continue
            _p_start = float(_pesi_val.iloc[0])
            _p_curr = float(_pesi_val.iloc[-1])
            _p_max = float(_pesi_val.max())
            _delta_kg = _p_curr - _p_start
            _delta_pct = ((_delta_kg / _p_start) * 100.0) if _p_start > 0 else 0.0
            _max_reps = int(_g_es["_r_num"].max())
            _best_1rm = float(_g_es["_1rm_num"].max())
            if _best_1rm <= 0.0:
                _calc_1rm = _g_es["_p_num"] * (1.0 + (_g_es["_r_num"] / 30.0))
                _best_1rm = float(_calc_1rm.max()) if not _calc_1rm.empty else 0.0
            _prog_rows.append({"Esercizio": _es_name, "Peso Iniziale (kg)": round(_p_start, 2), "Peso Attuale (kg)": round(_p_curr, 2), "Peso Max (kg)": round(_p_max, 2), "Delta (kg)": round(_delta_kg, 2), "Delta (%)": round(_delta_pct, 1), "Max Rip": _max_reps, "1RM Best (kg)": round(_best_1rm, 1)})
            _daily_best = _g_es.groupby(["Data", "Settimana"], dropna=False, sort=False).agg(_p_day=("_p_num", "max"), _r_day=("_r_num", "max"), _1rm_day=("_1rm_num", "max")).reset_index()
            _milestones = []
            _prev_p = None
            _prev_1rm = 0.0
            for _, _dr in _daily_best.iterrows():
                _dp = float(_dr["_p_day"])
                _dr_c = int(_dr["_r_day"])
                _d1 = float(_dr["_1rm_day"]) if float(_dr["_1rm_day"]) > 0 else (_dp * (1.0 + (_dr_c / 30.0)))
                _has_inc = (_prev_p is not None and _dp > _prev_p) or (_d1 > _prev_1rm and _prev_1rm > 0)
                if _prev_p is None or _has_inc:
                    _diff_s = f" (+{_dp - _prev_p:g} kg)" if (_prev_p is not None and _dp > _prev_p) else ""
                    _milestones.append(f"{_dr['Data']} ({_dr['Settimana']}): {_dp:g}kg×{_dr_c}{_diff_s} · 1RM~{_d1:.1f}kg")
                _prev_p = _dp if (_prev_p is None or _dp >= _prev_p) else _prev_p
                _prev_1rm = max(_prev_1rm, _d1)
            if _milestones:
                _prog_details.append((_es_name, _delta_kg, _milestones))
        if _prog_rows:
            st.dataframe(pd.DataFrame(_prog_rows), use_container_width=True, hide_index=True)
            for _es_m, _dkg_m, _ms_list in _prog_details:
                _badge = f"+{_dkg_m:g} kg" if _dkg_m > 0 else f"{_dkg_m:g} kg"
                with st.expander(f"🏆 {_es_m} · Variazione {_badge} ({len(_ms_list)} tappe)", expanded=False):
                    for _m_txt in _ms_list:
                        st.markdown(f"- {_m_txt}")
        else:
            st.caption("Nessun dato di carico numerico disponibile per calcolare la progressione.")

def _rp_ath_sec_1():
    global df_dati
    _c_sh1, _c_sh2 = st.columns([3.5, 1.5])
    with _c_sh1:
        st.markdown("#### 📋 Scheda di allenamento assegnata dal coach")
        st.caption(
            "Seleziona il giorno, espandi la seduta e registra le serie direttamente sull'esercizio."
        )
    _popup_open_k = f"wf_scheda_popup_open_{atleta}"
    _popup_session_k = f"wf_scheda_popup_sessione_{atleta}"
    if _popup_open_k not in st.session_state:
        st.session_state[_popup_open_k] = False

    with _c_sh2:
        st.write("")
        if hasattr(st, "dialog"):
            if st.button("📋 Apri in pop-up", key=f"open_dlg_scheda_{atleta}", use_container_width=True):
                st.session_state[_popup_open_k] = True
                st.rerun()

    if st.session_state.get(_popup_session_k):
        st.caption(
            f"Ultima seduta vista nel pop-up: **{st.session_state[_popup_session_k]}**. "
            "Puoi consultare la scheda qui sotto e aprire **Carica serie** su ogni esercizio."
        )

    if hasattr(st, "dialog") and st.session_state.get(_popup_open_k, False):
        @st.dialog(f"📋 Scheda Coach — {atleta.capitalize()}", width="large")
        def _dialog_scheda_iniziale():
            st.caption("Consulta la tua scheda assegnata e carica le serie direttamente dalla vista interattiva.")
            _mia_d = _calcola_pacchetto_atleta(atleta, int(st.session_state.get("giorni_sett_atleta", 4) or 4), df_dati, df_diario, df_profilo, df_scheda, df_macros)["scheda"].copy()
            _g_d = None
            if _mia_d.empty:
                st.info("Il coach non ha ancora caricato esercizi nella tua scheda.")
            else:
                _sess_d = sorted(
                    [x for x in _mia_d["Sessione"].dropna().astype(str).str.strip().unique() if x]
                )
                _g_d = st.selectbox("Giorno / seduta", _sess_d, key=f"dlg_giorno_{atleta}")
                _sub_d = _mia_d[_mia_d["Sessione"].astype(str).str.strip() == _g_d]
                for _, _r_d in _sub_d.iterrows():
                    _s_d = str(_r_d.get("Serie Target", "")).strip()
                    _rp_d = str(_r_d.get("Ripetizioni Target", "")).strip()
                    _rc_d = str(_r_d.get("RPE / Recupero", "")).strip()
                    _det_d = " · ".join([p for p in [f"{_s_d} serie" if _s_d else "", f"{_rp_d} rip" if _rp_d else "", f"Rec: {_rc_d}" if _rc_d else ""] if p])
                    st.markdown(f"- **{_r_d.get('Esercizio', '')}**" + (f" — `{_det_d}`" if _det_d else ""))
            if st.button("Chiudi e vai a Carica serie", key=f"close_dlg_scheda_{atleta}", use_container_width=True):
                if _g_d:
                    st.session_state[_popup_session_k] = _g_d
                st.session_state[_popup_open_k] = False
                st.rerun()
        _dialog_scheda_iniziale()

    mia_scheda = _calcola_pacchetto_atleta(atleta, int(st.session_state.get("giorni_sett_atleta", 4) or 4), df_dati, df_diario, df_profilo, df_scheda, df_macros)["scheda"].copy()
    if not mia_scheda.empty:
        mia_scheda["Ordine_num"] = pd.to_numeric(
            mia_scheda.get("Ordine", 999), errors="coerce"
        ).fillna(999)
        mia_scheda["GruppoMuscolare"] = mia_scheda["Esercizio"].apply(
            _classifica_gruppo_muscolare
        )
        ordine_gruppi_sch = [
            "Petto",
            "Dorso",
            "Spalle",
            "Gambe",
            "Bicipiti",
            "Tricipiti",
            "Addome / Core",
            "Altro",
        ]
        mia_scheda["_ord_g"] = mia_scheda["GruppoMuscolare"].apply(
            lambda g: ordine_gruppi_sch.index(g) if g in ordine_gruppi_sch else 99
        )
        sessioni_disponibili = sorted(
            [
                x
                for x in mia_scheda["Sessione"]
                .dropna()
                .astype(str)
                .str.strip()
                .unique()
                if x
            ]
        )
        if sessioni_disponibili:
            giorno_scelto = st.selectbox(
                "Seleziona giorno / seduta assegnata dal coach",
                sessioni_disponibili,
                key=f"ath_giorno_scheda_{atleta}",
            )
            g_sch = mia_scheda[
                mia_scheda["Sessione"].astype(str).str.strip() == giorno_scelto
            ].sort_values(by=["_ord_g", "Ordine_num", "Esercizio"])
            with st.expander(
                f"📋 Apri scheda: {giorno_scelto} ({len(g_sch)} esercizi)",
                expanded=False,
            ):
                for grp_nome, grp_rows in g_sch.groupby(
                    "GruppoMuscolare", sort=False
                ):
                    st.markdown(f"**{grp_nome}**")
                    for _, r_es in grp_rows.iterrows():
                        ser_v = str(r_es.get("Serie Target", "")).strip()
                        rep_v = str(r_es.get("Ripetizioni Target", "")).strip()
                        rec_v = str(r_es.get("RPE / Recupero", "")).strip()
                        not_v = str(r_es.get("Note Scheda", "")).strip()
                        dettagli = " · ".join(
                            [
                                p_x
                                for p_x in [
                                    f"{ser_v} serie" if ser_v else "",
                                    f"{rep_v} rip" if rep_v else "",
                                    f"Rec: {rec_v}" if rec_v else "",
                                ]
                                if p_x
                            ]
                        )
                        st.markdown(
                            f"- **{r_es.get('Esercizio', '')}**"
                            + (f" — `{dettagli}`" if dettagli else "")
                        )
                        if not_v:
                            st.caption(f"  📝 Note coach: {not_v}")
                        _es_nome_s = str(r_es.get("Esercizio", "")).strip()
                        import re as _re_ser
                        _ser_str = str(ser_v or "").strip()
                        _m_ser = _re_ser.search(r"(\d+)", _ser_str)
                        _n_ser_base = max(1, min(8, int(_m_ser.group(1)))) if _m_ser else 3
                        _dt_low_rif = str(data) if "data" in locals() and data else str(datetime.date.today())
                        _ath_low_k = str(atleta).strip().lower()
                        _df_low_pre = pd.DataFrame()
                        if isinstance(df_dati, pd.DataFrame) and not df_dati.empty and _es_nome_s:
                            _mask_low = (
                                (df_dati["Atleta"].astype(str).str.strip().str.lower() == _ath_low_k)
                                & (df_dati["Data"].astype(str).str.strip().str.slice(0, 10) == _dt_low_rif[:10])
                                & (df_dati["Esercizio"].astype(str).str.strip().str.lower() == _es_nome_s.strip().lower())
                            )
                            _df_low_pre = df_dati.loc[_mask_low].copy()
                            if not _df_low_pre.empty and "N_Serie" in _df_low_pre.columns:
                                _df_low_pre["_ns_ord"] = pd.to_numeric(_df_low_pre["N_Serie"], errors="coerce").fillna(999)
                                _df_low_pre = _df_low_pre.sort_values("_ns_ord")
                            if not _df_low_pre.empty:
                                _voci_low = []
                                for _, _rl in _df_low_pre.iterrows():
                                    _ns_l = _rl.get("N_Serie", "")
                                    _lbl_l = f"S{int(float(_ns_l))}" if str(_ns_l).strip() and pd.notna(pd.to_numeric(_ns_l, errors="coerce")) else "S"
                                    _kg_l = pd.to_numeric(_rl.get("Peso (kg)", 0), errors="coerce")
                                    _rp_l = pd.to_numeric(_rl.get("Ripetizioni", 0), errors="coerce")
                                    _rpe_l = str(_rl.get("RPE / RIR", "") or "").strip()
                                    _nt_l = str(_rl.get("Note", "") or "").strip()
                                    _kg_ls = f"{_kg_l:g}kg" if pd.notna(_kg_l) and _kg_l > 0 else "0kg"
                                    _rp_ls = f"{int(_rp_l)} rep" if pd.notna(_rp_l) and _rp_l > 0 else ""
                                    _core_l = " × ".join([x for x in [_kg_ls, _rp_ls] if x])
                                    if _rpe_l:
                                        _core_l += f" @{_rpe_l}"
                                    if _nt_l:
                                        _core_l += f" ({_nt_l})"
                                    _voci_low.append(f"{_lbl_l}: {_core_l}" if _core_l else _lbl_l)
                                if _voci_low:
                                    st.caption("✓ Caricato: " + " · ".join(_voci_low))

                        with st.expander(f"🏋️ Carica serie: {_es_nome_s}", expanded=False):
                            _low_by_idx = {}
                            _max_low_idx = 0
                            if not _df_low_pre.empty:
                                for _pos_l, (_, _rl_p) in enumerate(_df_low_pre.iterrows(), start=1):
                                    _ns_ln = pd.to_numeric(_rl_p.get("N_Serie", _pos_l), errors="coerce")
                                    _s_li = int(_ns_ln) if pd.notna(_ns_ln) and int(_ns_ln) >= 1 else _pos_l
                                    _low_by_idx[_s_li] = _rl_p
                                    if _s_li > _max_low_idx:
                                        _max_low_idx = _s_li
                            _wf_k0 = f"{_slug_k(atleta)}_{_slug_k(giorno_scelto)}_{_slug_k(_es_nome_s)}_{r_es.name}"
                            _key_box_s = f"wf_qser_{_wf_k0}"
                            _extra_k = f"{_key_box_s}_extra_ser"
                            _min_extra_l = max(0, _max_low_idx - _n_ser_base)
                            if _extra_k not in st.session_state:
                                st.session_state[_extra_k] = _min_extra_l
                            elif int(st.session_state.get(_extra_k, 0) or 0) < _min_extra_l:
                                st.session_state[_extra_k] = _min_extra_l
                            _extra_val = max(0, int(st.session_state.get(_extra_k, 0) or 0))
                            _n_ser_target = _n_ser_base + _extra_val
                            _low_sig = "|".join(
                                f"{k}:{v.get('Peso (kg)','')}:{v.get('Ripetizioni','')}:{v.get('RPE / RIR','')}:{v.get('Note','')}"
                                for k, v in sorted(_low_by_idx.items())
                            )
                            _ltok = hashlib.md5(_low_sig.encode("utf-8")).hexdigest()[:8] if _low_sig else "empty"
                            _c_add_s, _c_rem_s, _c_inf_s = st.columns([1.4, 1.4, 2.2])
                            with _c_add_s:
                                if st.button("➕ Serie extra", key=f"{_key_box_s}_add", use_container_width=True):
                                    st.session_state[_extra_k] = _extra_val + 1
                                    st.rerun()
                            with _c_rem_s:
                                if _extra_val > 0 and st.button("➖ Rimuovi extra", key=f"{_key_box_s}_rem", use_container_width=True):
                                    st.session_state[_extra_k] = _extra_val - 1
                                    st.rerun()
                            with _c_inf_s:
                                st.caption(f"Serie in scheda: {_n_ser_base}" + (f" (+{_extra_val} extra)" if _extra_val else ""))
                            with st.form(key=f"{_key_box_s}_form_{_ltok}", clear_on_submit=False):
                                _st_rows_s = []
                                for _idx_sr in range(1, _n_ser_target + 1):
                                    _rl_s = _low_by_idx.get(_idx_sr)
                                    _kg_li = ""
                                    _rp_li = ""
                                    _rpe_li = ""
                                    _nt_li = ""
                                    if _rl_s is not None:
                                        _kgl_n = pd.to_numeric(_rl_s.get("Peso (kg)", ""), errors="coerce")
                                        if pd.notna(_kgl_n) and _kgl_n > 0:
                                            _kg_li = f"{_kgl_n:g}"
                                        _rpl_n = pd.to_numeric(_rl_s.get("Ripetizioni", ""), errors="coerce")
                                        if pd.notna(_rpl_n) and _rpl_n > 0:
                                            _rp_li = f"{int(_rpl_n)}"
                                        _rpel_r = str(_rl_s.get("RPE / RIR", "") or "").strip()
                                        if _rpel_r and _rpel_r.lower() != "nan":
                                            _rpe_li = _rpel_r
                                        _ntl_r = str(_rl_s.get("Note", "") or "").strip()
                                        if _ntl_r and _ntl_r.lower() != "nan":
                                            _nt_li = _ntl_r
                                    st.markdown(f"**Serie {_idx_sr}**")
                                    _c_kg, _c_rp = st.columns(2)
                                    with _c_kg:
                                        _kg_raw = st.text_input("Peso (kg)", value=_kg_li, placeholder="es. 60 o 62.5", key=f"{_key_box_s}_kg_{_idx_sr}_{_ltok}")
                                        try:
                                            _kg_v = max(0.0, float(str(_kg_raw).strip().replace(",", "."))) if str(_kg_raw).strip() else 0.0
                                        except ValueError:
                                            _kg_v = 0.0
                                    with _c_rp:
                                        _rp_raw = st.text_input("Ripetizioni", value=_rp_li, placeholder="es. 8", key=f"{_key_box_s}_rp_{_idx_sr}_{_ltok}")
                                        try:
                                            _rp_v = max(0, int(float(str(_rp_raw).strip().replace(",", ".")))) if str(_rp_raw).strip() else 0
                                        except ValueError:
                                            _rp_v = 0
                                    _c_rpe, _c_nt = st.columns([1, 2])
                                    with _c_rpe:
                                        _rpe_v = st.text_input("RPE / RIR", value=_rpe_li, placeholder="es. 8", key=f"{_key_box_s}_rpe_{_idx_sr}_{_ltok}")
                                    with _c_nt:
                                        _nt_v = st.text_input(f"Nota Serie {_idx_sr}", value=_nt_li, placeholder="Facoltativa...", key=f"{_key_box_s}_nt_{_idx_sr}_{_ltok}")
                                    _st_rows_s.append((_idx_sr, float(_kg_v), int(_rp_v), _rpe_v.strip(), _nt_v.strip()))
                                _sub_s = st.form_submit_button(f"Salva serie {_es_nome_s}", use_container_width=True)
                                if _sub_s:
                                    _righe_da_salvare = [
                                        x for x in _st_rows_s if (x[1] > 0 or x[2] > 0 or x[3] or x[4])
                                    ]
                                    if not _righe_da_salvare:
                                        st.warning("Compila almeno una serie prima di salvare.")
                                    else:
                                        _ath_clean_s = str(atleta).strip().lower()
                                        _dt_rif_s = str(data) if "data" in locals() and data else str(datetime.date.today())
                                        _sess_rif_s = str(giorno_scelto).strip()
                                        _es_rif_s = str(_es_nome_s).strip()
                                        _ath_pool_s = df_dati[df_dati["Atleta"].astype(str).str.strip().str.lower() == _ath_clean_s]
                                        _dt_pool_s = sorted(
                                            set([str(d) for d in _ath_pool_s["Data"].dropna().tolist() if str(d)] + [_dt_rif_s])
                                        )
                                        _sett_s = calcola_settimana_atleta(_dt_rif_s, giorni_sett_attuale, _dt_pool_s)
                                        _mask_es_esist = (
                                            (df_dati["Atleta"].astype(str).str.strip().str.lower() == _ath_clean_s)
                                            & (df_dati["Data"].astype(str).str.strip().str.slice(0, 10) == _dt_rif_s[:10])
                                            & (df_dati["Sessione"].astype(str).str.strip() == _sess_rif_s)
                                            & (df_dati["Esercizio"].astype(str).str.strip().str.lower() == _es_rif_s.lower())
                                        )
                                        _max_ns_s = pd.to_numeric(df_dati.loc[_mask_es_esist, "N_Serie"], errors="coerce").max()
                                        _n_esist_s = int(_max_ns_s) if pd.notna(_max_ns_s) else 0
                                        _nuove_righe_list = []
                                        for _offset_i, (_, _p_kg, _p_rp, _p_rpe, _p_nt) in enumerate(_righe_da_salvare, start=1):
                                            _ns_num = _n_esist_s + _offset_i
                                            _rm_s = calcola_1rm(_p_kg, _p_rp)
                                            _nuove_righe_list.append([
                                                _ath_clean_s,
                                                _sett_s,
                                                _sess_rif_s,
                                                _es_rif_s,
                                                _ns_num,
                                                _p_kg,
                                                1,
                                                _p_rp,
                                                _p_rpe,
                                                _rm_s,
                                                _dt_rif_s,
                                                _p_nt,
                                            ])
                                        _nuove_df_list = _nuove_righe_list
                                        df_dati = pd.concat([df_dati, pd.DataFrame(_nuove_righe_list, columns=COLONNE_DATI)], ignore_index=True)
                                        salva_csv_sicuro(df_dati, FILE_DATI)
                                        st.session_state.pop("__gs_cache_carichi_atleti", None)
                                        if "_msg_serie_key" in locals():
                                            st.session_state[_msg_serie_key] = f"Salvate {len(_nuove_df_list)} serie per {_es_rif_s} ({_sett_s} · {_dt_rif_s})."
                                        st.rerun()
    else:
        st.info("Il coach non ha ancora caricato esercizi nella tua scheda.")

def riallinea_settimane_atleta(df_dati, df_diario, df_profilo, atleta, giorni_sett):
    return df_dati, df_diario, df_profilo

def _rp_ath_sec_2():
    global df_dati, df_diario, df_profilo, df_scheda, df_macros
    global df_diario
    with st.form("feedback_sessione", clear_on_submit=True):
        st.markdown("#### Valutazione della singola sessione")

        s_col1, s_col2 = st.columns(2)
        with s_col1:
            data_sessione = st.date_input(
                "Giorno della sessione", value=datetime.date.today()
            )
        with s_col2:
            sessione_fb = st.selectbox("Sessione", opzioni_sessioni, key="wf_sessione_3632")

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
            salva_csv_sicuro(df_diario, FILE_DIARIO)
            st.success("Feedback della sessione e note al coach salvati!")
            st.rerun()

    miei_diari = _calcola_pacchetto_atleta(atleta, int(st.session_state.get("giorni_sett_atleta", 4) or 4), df_dati, df_diario, df_profilo, df_scheda, df_macros)["diario"].copy()
    if not miei_diari.empty:
        st.markdown("#### Storico valutazioni sessione")
        st.dataframe(
            miei_diari.drop(columns=["Atleta"]).sort_values(
                by="Data", ascending=False
            ),
            use_container_width=True,
            hide_index=True,
        )

def _rp_ath_sec_3():
    global df_profilo, df_dati, df_diario, df_scheda, df_macros
    miei_prof = _calcola_pacchetto_atleta(atleta, int(st.session_state.get("giorni_sett_atleta", 4) or 4), df_dati, df_diario, df_profilo, df_scheda, df_macros)["profilo"].copy()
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
            height=80,
        )
        if st.form_submit_button(
            "📌 Salva check fisico e digestivo", use_container_width=True
        ):
            _ult_m = (
                df_profilo[df_profilo["Atleta"].astype(str).str.strip().str.lower() == str(atleta).strip().lower()].iloc[-1]
                if (not df_profilo.empty and not df_profilo[df_profilo["Atleta"].astype(str).str.strip().str.lower() == str(atleta).strip().lower()].empty)
                else pd.Series(dtype="object")
            )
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
                        float(_ult_m.get("Vita (cm)", 0.0) or 0.0),
                        float(_ult_m.get("Fianchi (cm)", 0.0) or 0.0),
                        float(_ult_m.get("Torace (cm)", 0.0) or 0.0),
                        float(_ult_m.get("Braccio (cm)", 0.0) or 0.0),
                        float(_ult_m.get("Coscia (cm)", 0.0) or 0.0),
                        float(_ult_m.get("Collo (cm)", 0.0) or 0.0),
                        str(_ult_m.get("Note Misure", "") or "").strip(),
                    ]
                ],
                columns=COLONNE_PROFILO,
            )
            df_profilo = pd.concat([df_profilo, nuovo_prof], ignore_index=True)
            df_dati, df_diario, df_profilo = riallinea_settimane_atleta(
                df_dati, df_diario, df_profilo, atleta, giorni_sett_attuale
            )
            salva_csv_sicuro(df_profilo, FILE_PROFILO)
            st.success("Check fisico e digestivo salvato con successo!")
            st.rerun()

    with st.expander("📏 Misure Corporee (sezione separata)", expanded=False):
        _m_ath = df_profilo[df_profilo["Atleta"].astype(str).str.strip().str.lower() == str(atleta).strip().lower()] if not df_profilo.empty else pd.DataFrame(columns=COLONNE_PROFILO)
        _m_ult = _m_ath.iloc[-1] if not _m_ath.empty else pd.Series(dtype="object")
        with st.form(f"form_misure_separate_{atleta}", clear_on_submit=False):
            mc1, mc2 = st.columns(2)
            with mc1:
                mis_vita = st.number_input("Vita (cm)", min_value=0.0, max_value=250.0, value=float(_m_ult.get("Vita (cm)", 0.0) or 0.0), step=0.5, key=f"mv_{atleta}")
                mis_torace = st.number_input("Torace (cm)", min_value=0.0, max_value=250.0, value=float(_m_ult.get("Torace (cm)", 0.0) or 0.0), step=0.5, key=f"mt_{atleta}")
                mis_coscia = st.number_input("Coscia (cm)", min_value=0.0, max_value=200.0, value=float(_m_ult.get("Coscia (cm)", 0.0) or 0.0), step=0.5, key=f"mc_{atleta}")
            with mc2:
                mis_fianchi = st.number_input("Fianchi (cm)", min_value=0.0, max_value=250.0, value=float(_m_ult.get("Fianchi (cm)", 0.0) or 0.0), step=0.5, key=f"mf_{atleta}")
                mis_braccio = st.number_input("Braccio (cm)", min_value=0.0, max_value=150.0, value=float(_m_ult.get("Braccio (cm)", 0.0) or 0.0), step=0.5, key=f"mb_{atleta}")
                mis_collo = st.number_input("Collo (cm)", min_value=0.0, max_value=120.0, value=float(_m_ult.get("Collo (cm)", 0.0) or 0.0), step=0.5, key=f"mk_{atleta}")
            note_misure = st.text_input("Note misure", value=str(_m_ult.get("Note Misure", "") or ""), key=f"mn_{atleta}")
            if st.form_submit_button("💾 Salva misure corporee", use_container_width=True):
                _dt_m = str(datetime.date.today())
                _sett_m = calcola_settimana_atleta(_dt_m, giorni_sett_attuale, date_atleta_lista + [_dt_m])
                _nuovo_m = pd.DataFrame(
                    [
                        [
                            atleta,
                            _dt_m,
                            _sett_m,
                            float(_m_ult.get("Peso Corporeo (kg)", peso_default) or peso_default),
                            int(_m_ult.get("Altezza (cm)", altezza_default) or altezza_default),
                            int(_m_ult.get("Fame (1-10)", 6) or 6),
                            str(_m_ult.get("Problemi Digestivi", "Nessuno (digestione regolare)") or "Nessuno (digestione regolare)"),
                            str(_m_ult.get("Dettagli Digestione / Alimentazione", "") or "").strip(),
                            float(mis_vita),
                            float(mis_fianchi),
                            float(mis_torace),
                            float(mis_braccio),
                            float(mis_coscia),
                            float(mis_collo),
                            note_misure.strip(),
                        ]
                    ],
                    columns=COLONNE_PROFILO,
                )
                df_profilo = pd.concat([df_profilo, _nuovo_m], ignore_index=True)
                df_dati, df_diario, df_profilo = riallinea_settimane_atleta(
                    df_dati, df_diario, df_profilo, atleta, giorni_sett_attuale
                )
                salva_csv_sicuro(df_profilo, FILE_PROFILO)
                st.success("Misure corporee salvate!")
                st.rerun()

    miei_prof = _calcola_pacchetto_atleta(atleta, int(st.session_state.get("giorni_sett_atleta", 4) or 4), df_dati, df_diario, df_profilo, df_scheda, df_macros)["profilo"].copy()
    if not miei_prof.empty:
        ultimo = miei_prof.iloc[-1]
        _w_bmi = pd.to_numeric(str(ultimo.get("Peso Corporeo (kg)", 0) or "0").replace(",", ".").strip(), errors="coerce")
        _h_bmi = pd.to_numeric(str(ultimo.get("Altezza (cm)", 0) or "0").replace(",", ".").strip(), errors="coerce")
        _h_m = (0.0 if pd.isna(_h_bmi) else float(_h_bmi)) / 100.0
        _w_kg = 0.0 if pd.isna(_w_bmi) else float(_w_bmi)
        bmi = round(_w_kg / (_h_m ** 2), 1) if _h_m > 0 else 0.0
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
            grafico_mobile_pulito(miei_prof.sort_values("Data")[["Data", "Peso Corporeo (kg)"]], "Peso Corporeo (kg)", "Peso (kg)")

        st.dataframe(
            miei_prof.drop(columns=["Atleta"]).sort_values(
                by="Data", ascending=False
            ),
            use_container_width=True,
            hide_index=True,
        )

def _rp_ath_sec_4():
    global df_chat
    st.markdown("### 💬 Chat Privata con il Coach")
    st.caption("Scrivi qui al tuo coach in privato: solo tu e il coach potete leggere questi messaggi.")
    df_chat = render_thread_chat(
        df_chat,
        atleta,
        chiave_prefisso=f"ath_chat_{atleta}",
        consenti_elimina=False,
    )
    with st.form(f"form_chat_atleta_{atleta}", clear_on_submit=True):
        msg_ath_in = st.text_area(
            "Il tuo messaggio per il coach",
            height=80,
            placeholder="Chiedi chiarimenti sulla scheda, sui macro, su un esercizio o aggiorna su come ti senti...",
        )
        if st.form_submit_button("📤 Invia al coach", use_container_width=True):
            if msg_ath_in.strip():
                now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
                nuova_m = pd.DataFrame(
                    [
                        [
                            now_str,
                            atleta,
                            atleta,
                            "atleta",
                            msg_ath_in.strip(),
                        ]
                    ],
                    columns=COLONNE_CHAT,
                )
                df_chat = pd.concat([df_chat, nuova_m], ignore_index=True)
                salva_csv_sicuro(df_chat, FILE_CHAT)
                st.rerun()
            else:
                st.warning("Scrivi un messaggio prima di inviare.")

def _rp_ath_sec_5():
    st.markdown("### 👤 Il mio Profilo")
    mask_p = df_utenti["Username"].astype(str).str.strip().str.lower() == str(atleta).strip().lower()
    avatar_att = ""
    stato_att = "Attivo"
    scad_att = ""
    email_att = ""
    if mask_p.any():
        riga_p = df_utenti.loc[mask_p].iloc[0]
        avatar_att = str(riga_p.get("Avatar", "") or "").strip()
        stato_att = str(riga_p.get("Stato", "Attivo") or "Attivo").strip()
        scad_att = str(riga_p.get("ScadenzaAbbonamento", "") or riga_p.get("Scadenza", "") or "").strip()
        email_att = str(riga_p.get("Email", "") or "").strip()

    iniziali = "".join([w[0].upper() for w in str(atleta).replace("_", " ").split() if w])[:2] or "AT"
    if avatar_att.startswith("data:image/"):
        avatar_html = f'<img src="{avatar_att}" style="width:76px;height:76px;border-radius:14px;object-fit:cover;border:2px solid var(--primary, #E11D48);" />'
    else:
        avatar_html = (
            f'<div style="width:76px;height:76px;border-radius:14px;display:flex;align-items:center;'
            f'justify-content:center;font-weight:700;font-size:1.35rem;background:rgba(225,29,72,0.16);'
            f'border:2px solid var(--primary, #E11D48);">{iniziali}</div>'
        )

    st.markdown(
        f"""
        <div class="rp-card-soft" style="display:flex;align-items:center;gap:14px;">
            {avatar_html}
            <div>
                <div style="font-size:1.15rem;font-weight:700;letter-spacing:0.03em;">{str(atleta).upper()}</div>
                <div style="opacity:0.8;font-size:0.9rem;">@{str(atleta).lower()} • Stato: {stato_att}</div>
                {f'<div style="opacity:0.75;font-size:0.85rem;">Email: {email_att}</div>' if email_att else ''}
                {f'<div style="opacity:0.75;font-size:0.85rem;">Scadenza: {scad_att}</div>' if scad_att else ''}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.expander("🖼️ Immagine profilo", expanded=not bool(avatar_att)):
        up_avatar = st.file_uploader(
            "Carica o aggiorna la tua foto profilo",
            type=["png", "jpg", "jpeg", "webp"],
            key=f"up_avatar_{atleta}",
        )
        c_av1, c_av2 = st.columns([2, 1])
        with c_av1:
            if st.button("Salva foto profilo", key=f"btn_save_avatar_{atleta}", use_container_width=True):
                if up_avatar is not None and mask_p.any():
                    b64_img = _componi_avatar_base64(up_avatar)
                    df_utenti.loc[mask_p, "Avatar"] = b64_img
                    salva_csv_sicuro(df_utenti, FILE_UTENTI)
                    st.success("Foto profilo aggiornata!")
                    st.rerun()
                else:
                    st.warning("Seleziona prima un'immagine.")
        with c_av2:
            if avatar_att and st.button("Rimuovi", key=f"btn_del_avatar_{atleta}", use_container_width=True):
                if mask_p.any():
                    df_utenti.loc[mask_p, "Avatar"] = ""
                    salva_csv_sicuro(df_utenti, FILE_UTENTI)
                    st.success("Foto profilo rimossa.")
                    st.rerun()

def _rp_ath_sec_6():
    global df_profilo
    _cp_view = _carica_profilo_coach()

    with st.expander("📧 Email account & Recupero password", expanded=False):
        st.caption("Associa o aggiorna la tua email per poter recuperare la password in autonomia.")
        nuova_email_ath = st.text_input(
            "Indirizzo email",
            value=email_corr,
            key=f"email_ath_{atleta}",
            placeholder="nome@esempio.com",
        ).strip()
        if st.button("Salva email", key=f"salva_email_ath_{atleta}"):
            if nuova_email_ath and ("@" not in nuova_email_ath or "." not in nuova_email_ath.split("@")[-1]):
                st.error("Inserisci un indirizzo email valido.")
            else:
                df_utenti.loc[mask_ath_acc, "Email"] = nuova_email_ath
                salva_csv_sicuro(df_utenti, FILE_UTENTI)
                st.success("Email aggiornata e salvata!")
                st.rerun()



        with st.expander("📁 Documenti e file", expanded=False):
            _f_paths = []
            for _f in _file_coach_ath:
                _raw = (_f.get("path") or _f.get("file") or _f.get("name")) if isinstance(_f, dict) else (_f[0] if isinstance(_f, (tuple, list)) and _f else _f)
                if isinstance(_raw, (str, Path)) and str(_raw).strip():
                    _f_paths.append(Path(str(_raw)))
            for _idx_f, _f_item in enumerate(_f_paths):
                if not _f_item.exists() or not _f_item.is_file():
                    continue
                _b_f = _f_item.read_bytes()
                _is_img = _f_item.suffix.lower() in _img_ext_c
                _ico_f = "🖼️" if _is_img else "📄"
                _c1, _c2 = st.columns([4, 1.3])
                with _c1:
                    st.markdown(f"<small>{_ico_f} <strong>{_f_item.name}</strong></small>", unsafe_allow_html=True)
                with _c2:
                    st.download_button(
                        label="⬇️ Scarica",
                        data=_b_f,
                        file_name=_f_item.name,
                        key=f"dl_ath_file_{str(atleta).strip().lower()}_{_idx_f}_{_f_item.name}",
                            use_container_width=True,
                        )

    st.markdown(f"### ℹ️ {_cp_view.get('nome', 'RP Coaching')} — Coach & Info")
    if _cp_view.get('avatar_b64'):
        st.markdown(f'<img src="{_normalizza_avatar_src(_cp_view["avatar_b64"])}" style="width:96px;height:96px;border-radius:50%;object-fit:cover;margin-bottom:8px;" />', unsafe_allow_html=True)
    elif Path('logo_rp.jpg').exists():
        st.image('logo_rp.jpg', width=120)
    st.markdown(f"#### {_cp_view.get('nome', 'RP Coaching')} — {_cp_view.get('titolo', 'Il tuo Coach')}")
    if _cp_view.get('bio'):
        st.caption(_cp_view['bio'])
    _wa_raw = ''.join(ch for ch in str(_cp_view.get('whatsapp', '') or '') if ch.isdigit())
    _ig_raw = str(_cp_view.get('instagram', '') or '').strip().lstrip('@')
    _em_raw = str(_cp_view.get('email', '') or '').strip()
    _contatti_items = []
    if _wa_raw:
        _contatti_items.append(f'• WhatsApp: <a href="https://wa.me/{_wa_raw}" target="_blank">Scrivimi su WhatsApp</a>')
    if _ig_raw:
        _contatti_items.append(f'• Instagram: <a href="https://instagram.com/{_ig_raw}" target="_blank">@{_ig_raw}</a>')
    if _em_raw:
        _contatti_items.append(f'• Email: <a href="mailto:{_em_raw}">{_em_raw}</a>')
    _contatti_html = '<br/>'.join(_contatti_items) if _contatti_items else 'Contatti non impostati'
    st.markdown(
        f"""
        <div class="rp-card-soft">
            <strong>Contatti diretti</strong><br/>
            <small>{_contatti_html}</small>
        </div>
        <div class="rp-card-soft">
            <strong>Versione Piattaforma</strong><br/>
            <small>RP Coaching Web App • Edizione 2026</small>
        </div>
        """,
        unsafe_allow_html=True,
    )

import base64
import datetime
import hashlib
import hmac
import os
import re
from pathlib import Path
import secrets
import time
import pandas as pd
from PIL import Image
import streamlit as st
import streamlit.components.v1 as components

def _componi_avatar_base64(uploaded_file):
    if uploaded_file is None:
        return ""
    try:
        raw = uploaded_file.getvalue() if hasattr(uploaded_file, "getvalue") else uploaded_file.read()
    except Exception:
        return ""
    if not raw:
        return ""
    try:
        import base64, io
        from PIL import Image
        img = Image.open(io.BytesIO(raw))
        img = img.convert("RGB")
        img.thumbnail((256, 256))
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=85)
        b64 = base64.b64encode(buf.getvalue()).decode("ascii")
        return f"data:image/jpeg;base64,{b64}"
    except Exception:
        import base64
        mime = getattr(uploaded_file, "type", "") or "image/png"
        b64 = base64.b64encode(raw).decode("ascii")
        return f"data:{mime};base64,{b64}"


def _normalizza_avatar_src(val):
    if val is None:
        return ""
    s = str(val).strip()
    if not s or s.lower() in ("nan", "none", "null"):
        return ""
    if s.startswith(("data:image/", "http://", "https://", "/")):
        return s
    return f"data:image/jpeg;base64,{s}"

def _safe_int(val, default=0):
    if val is None:
        return int(default)
    try:
        if hasattr(val, "iloc"):
            val = val.iloc[0] if len(val) > 0 else default
    except Exception:
        pass
    try:
        num = pd.to_numeric(str(val).replace(",", ".").strip(), errors="coerce")
        return int(float(num)) if pd.notna(num) else int(default)
    except Exception:
        return int(default)

def _coerce_numeric_cols(df, cols):
    if df is None or getattr(df, "empty", True):
        return df
    for c in cols:
        if c in df.columns:
            df[c] = pd.to_numeric(
                df[c].astype("string").str.replace(",", ".", regex=False).str.strip(),
                errors="coerce",
            )
    return df
FILE_UTENTI = "utenti.csv"
FILE_DATI = "carichi_atleti.csv"
FILE_DIARIO = "diario_sessioni.csv"
FILE_PROFILO = "profilo_benessere.csv"
FILE_SCHEDA = "scheda_atleti.csv"
FILE_MACROS = "macros_atleti.csv"
FILE_CHAT = "chat_privata.csv"
COLONNE_CHAT = ["Timestamp", "Atleta", "Mittente", "Ruolo", "Messaggio"]

LOGO_FILES = ["logo_rp.jpg", "logo_rp.png", "logo_rp.jpeg", "unnamed.jpg"]

COLONNE_UTENTI = ["Username", "PinHash", "Stato", "Scadenza", "GiorniSettimana", "Email", "ScadenzaAbbonamento", "NotaScadenza", "Avatar"]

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
    "Vita (cm)",
    "Fianchi (cm)",
    "Torace (cm)",
    "Braccio (cm)",
    "Coscia (cm)",
    "Collo (cm)",
    "Note Misure",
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

COLONNE_MACROS = [
    "Atleta",
    "Tipo Giorno",
    "Obiettivo",
    "Calorie (kcal)",
    "Proteine (g)",
    "Carboidrati (g)",
    "Grassi (g)",
    "Acqua (L)",
    "Ultimo Aggiornamento",
    "Note Nutrizionali",
]

COACH_USERS = {"coach", "admin", "coachrp"}
VITASTRONG_CODE = "RAFFAP99"
VITASTRONG_DISCOUNT = "20%"

OPZIONI_RPE = [
    "RPE 10 (Cedimento)",
    "RPE 9.5 (1 RIR)",
    "RPE 9 (2 RIR)",
    "RPE 8 (3 RIR)",
    "RPE 7 o meno (Facile)",
]

LISTA_ESERCIZI_ESTESA = [
    # --- PETTO ---
    "Panca Piana con Bilanciere",
    "Panca Inclinata con Bilanciere",
    "Panca Declinata con Bilanciere",
    "Panca Piana con Manubri",
    "Panca Inclinata con Manubri",
    "Panca Inclinata con Manubri (30°/45°)",
    "Panca Declinata con Manubri",
    "Croci ai Cavi",
    "Croci ai Cavi Alti",
    "Croci ai Cavi Bassi",
    "Croci con Manubri",
    "Chest Press",
    "Chest Press Convergente",
    "Pectoral Machine",
    "Dip alle Parallele (Petto)",
    "Piegamenti sulle Braccia (Push-up)",
    "Push-up con Zavorra",
    "Pullover con Manubrio",
    # --- DORSO ---
    "Trazioni alla Sbarra (Pull-up)",
    "Trazioni Zavorrate",
    "Lat Machine Avanti",
    "Lat Machine Presa Inversa",
    "Lat Machine Presa Neutra",
    "Lat Machine Unilaterale",
    "Rematore con Bilanciere",
    "Pendlay Row",
    "Rematore con Manubrio",
    "Rematore su Panca (Chest-Supported Row)",
    "Pulley Basso",
    "Pulley Basso Presa Neutra / Triangolo",
    "T-Bar Row",
    "Pulldown a Braccia Tese",
    "Chin-up",
    "Hyperextension / Back Extension",
    # --- GAMBE ---
    "Squat con Bilanciere",
    "Low Bar Squat",
    "High Bar Squat",
    "Front Squat",
    "Goblet Squat",
    "Belt Squat",
    "Leg Press 45°",
    "Leg Press 45° Piedi Alti",
    "Leg Press 45° Piedi Bassi",
    "Leg Press 45° Piedi Stretti",
    "Leg Press 45° Piedi Larghi",
    "Leg Press 45° Unilaterale (1 Gamba)",
    "Leg Press Orizzontale",
    "Leg Press Orizzontale Unilaterale",
    "Leg Press Verticale",
    "Hack Squat",
    "Hack Squat Inverso (Reverse)",
    "Hack Squat Unilaterale",
    "Pendulum Squat",
    "Affondi con Manubri",
    "Affondi con Bilanciere",
    "Affondi in Camminata",
    "Affondi Bulgari (Bulgarian Split Squat)",
    "Step-up su Box / Panca",
    "Stacco da Terra (Conventional)",
    "Trap Bar Deadlift",
    "Stacco Sumo",
    "Stacco Romeno (RDL)",
    "Stacco Romeno con Manubri",
    "Stacco Romeno Unilaterale",
    "Good Morning con Bilanciere",
    "Leg Extension",
    "Leg Extension Unilaterale",
    "Leg Curl Sdraiato",
    "Leg Curl Seduto",
    "Leg Curl Unilaterale",
    "Nordic Curl",
    "Hip Thrust con Bilanciere",
    "Hip Thrust alla Macchina",
    "Glute Bridge",
    "Calf Raise in Piedi",
    "Calf Raise Seduto",
    "Calf Raise alla Leg Press",
    "Calf Raise Unilaterale",
    "Abductor Machine",
    "Adductor Machine",
    # --- SPALLE ---
    "Military Press (Lento Avanti)",
    "Push Press",
    "Lento con Manubri da Seduto",
    "Lento con Manubri in Piedi",
    "Shoulder Press Machine",
    "Arnold Press",
    "Alzate Laterali con Manubri",
    "Alzate Laterali ai Cavi",
    "Alzate Laterali su Panca Inclinata",
    "Alzate Laterali alla Macchina",
    "Alzate Laterali 90° (Posteriori)",
    "Rear Delt Machine (Pectoral Reverse)",
    "Face Pull",
    "Alzate Frontali",
    "Scrollate con Bilanciere (Shrugs)",
    "Scrollate con Manubri (Shrugs)",
    # --- BRACCIA ---
    "Drag Curl",
    "Curl con Bilanciere",
    "Curl con Bilanciere EZ",
    "Curl con Manubri",
    "Curl con Manubri su Panca Inclinata",
    "Curl a Martello (Hammer Curl)",
    "Curl ai Cavi",
    "Curl ai Cavi con Corda",
    "Curl Concentrato",
    "Preacher Curl (Scott Curl)",
    "Spider Curl",
    "Panca Piana Presa Stretta",
    "French Press con Bilanciere EZ",
    "Skullcrusher con Manubri",
    "Pushdown ai Cavi per Tricipiti",
    "Pushdown con Corda ai Cavi",
    "Pushdown Presa Inversa ai Cavi",
    "Estensioni Tricipiti Sopra la Testa (Manubrio/Cavo)",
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
@st.cache_data(show_spinner=False)
def _carica_page_icon(path_str: str | None, mtime: float = 0.0):
    if not path_str:
        return "🐺"
    try:
        return Image.open(path_str)
    except OSError:
        return "🐺"

page_icon_val = _carica_page_icon(str(logo_path), Path(logo_path).stat().st_mtime) if logo_path and Path(logo_path).exists() else "🐺"

st.set_page_config(
    page_title="RP Coaching - Performance & Coaching",
    page_icon=page_icon_val,
    layout="centered",
)
st.markdown("""<style>div.stButton > button, div.stFormSubmitButton > button, [data-testid="stExpander"] summary {transition: transform 0.05s ease, background-color 0.08s ease, border-color 0.08s ease !important;}div.stButton > button:active, div.stFormSubmitButton > button:active, [data-testid="stExpander"] summary:active {transform: scale(0.985) !important;background-color: #d92344 !important;color: #ffffff !important;}</style>""", unsafe_allow_html=True)

st.markdown("""
<style>
/* MOBILE_RESPONSIVE_PALESTRA_V1 */
@media (max-width: 768px) {
  .block-container { padding-top: 1rem !important; padding-left: 0.75rem !important; padding-right: 0.75rem !important; max-width: 100% !important; }
  [data-testid="stHorizontalBlock"] { flex-direction: column !important; gap: 0.5rem !important; }
  [data-testid="stHorizontalBlock"] > [data-testid="column"] { width: 100% !important; flex: 1 1 100% !important; min-width: 100% !important; }
  .stButton > button, .stFormSubmitButton > button { min-height: 44px !important; font-size: 0.95rem !important; }
  [data-testid="stDataFrame"] { font-size: 0.82rem !important; }
  h1 { font-size: 1.45rem !important; } h2 { font-size: 1.25rem !important; } h3 { font-size: 1.1rem !important; }
}
</style>
""", unsafe_allow_html=True)

# _wf_mobile_css_v2

st.markdown('''
<style>
@media (max-width: 768px) {
  .block-container {
    padding-left: 0.85rem !important;
    padding-right: 0.85rem !important;
    padding-top: 1rem !important;
  }
  [data-testid="stHorizontalBlock"] {
    flex-direction: column !important;
    gap: 0.45rem !important;
  }
  [data-testid="stHorizontalBlock"] > div {
    width: 100% !important;
    flex: 1 1 100% !important;
  }
  input, textarea {
    font-size: 16px !important;
    min-height: 2.6rem !important;
  }
  .stButton > button, .stDownloadButton > button {
    width: 100% !important;
    min-height: 2.8rem !important;
    font-size: 1rem !important;
  }
}
</style>
''', unsafe_allow_html=True)

st.markdown("""
<style>
  :root, .stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
    color-scheme: dark !important;
  }
  .stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
    background: transparent !important;
    background-color: transparent !important;
    color: #F8FAFC !important;
  }
  [data-testid="stSidebar"] {
    background-color: #161B22 !important;
    color: #F8FAFC !important;
  }
  [data-testid="stExpander"], [data-testid="stForm"], div[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: #161B22 !important;
    color: #F8FAFC !important;
    border-color: rgba(255, 255, 255, 0.12) !important;
  }
  p, span, label, h1, h2, h3, h4, .stMarkdown, .stCaption {
    color: #F8FAFC !important;
  }
  input, textarea, [data-baseweb="select"] > div {
    background-color: #1E2430 !important;
    color: #F8FAFC !important;
    border-color: rgba(255, 255, 255, 0.18) !important;
  }
</style>
""", unsafe_allow_html=True)

# === SFONDO LUPO FUOCO SOTTOIMPRESSIONE ===
@st.cache_data(show_spinner=False)
def _carica_lupo_b64(percorso: str, mtime: float, size: int) -> str:
    import base64
    path_obj = Path(percorso)
    if not path_obj.exists():
        return ""
    return base64.b64encode(path_obj.read_bytes()).decode("ascii")

def _get_lupo_src() -> str:
    img_path = Path("assets/lupo_fuoco.jpg")
    if not img_path.exists():
        return ""
    st_info = img_path.stat()
    b64 = _carica_lupo_b64(str(img_path), st_info.st_mtime, st_info.st_size)
    return f"data:image/jpeg;base64,{b64}" if b64 else ""

def _render_lupo_sfondo() -> None:
    src = _get_lupo_src()
    if not src:
        return
    st.markdown(
        f"""
        <style>
        html, body, .stApp, [data-testid="stAppViewContainer"] {{
            background-color: #0e1013 !important;
        }}
        [data-testid="stAppViewContainer"],
        [data-testid="stHeader"] {{
            background: transparent !important;
        }}
        .rp-watermark-layer {{
            position: fixed;
            inset: 0;
            display: flex;
            align-items: center;
            justify-content: center;
            pointer-events: none;
            z-index: 0;
            overflow: hidden;
        }}
        .rp-watermark-layer img {{
            width: min(72vw, 720px);
            max-height: 78vh;
            object-fit: contain;
            opacity: 0.20;
            filter: drop-shadow(0 0 28px rgba(255, 85, 0, 0.25));
        }}
        .rp-intro-hero {{
            position: relative;
            z-index: 2;
            display: flex;
            justify-content: center;
            align-items: center;
            margin: 0.15rem auto 1.1rem auto;
            padding: 0.25rem 0.5rem;
        }}
        .rp-intro-hero img {{
            width: min(460px, 90vw);
            max-height: 380px;
            object-fit: contain;
            border-radius: 18px;
            box-shadow: 0 12px 36px rgba(0, 0, 0, 0.65), 0 0 24px rgba(255, 90, 0, 0.25);
        }}
        [data-testid="stAppViewContainer"] > .main,
        [data-testid="stSidebar"] {{
            position: relative;
            z-index: 1;
        }}
        [data-testid="stSidebar"] > div:first-child {{
            background-color: rgba(22, 27, 34, 0.92) !important;
        }}
        [data-testid="stExpander"],
        [data-testid="stForm"],
        div[data-testid="stVerticalBlockBorderWrapper"] {{
            background-color: rgba(22, 27, 34, 0.90) !important;
        }}
        </style>
        <div class="rp-watermark-layer">
            <img src="{src}" alt="RP Coaching Watermark" />
        </div>
        """,
        unsafe_allow_html=True,
    )

def _render_lupo_intro_top() -> None:
    src = _get_lupo_src()
    if not src:
        return
    st.markdown(
        f"""
        <div class="rp-intro-hero">
            <img src="{src}" alt="RP Coaching Intro" />
        </div>
        """,
        unsafe_allow_html=True,
    )

_render_lupo_sfondo()
# === FINE SFONDO LUPO FUOCO SOTTOIMPRESSIONE ===





@st.cache_data(ttl=60, show_spinner=False)
def _rp_elenco_file_drive(athlete_filter: str | None = None):
    items = []
    try:
        folder_id = str(st.secrets.get("DRIVE_FOLDER_ID", "")).strip()
        sa_raw = st.secrets.get("gcp_service_account", None)
        if not folder_id or not sa_raw:
            return items
        from google.oauth2 import service_account
        from googleapiclient.discovery import build

        sa_info = dict(sa_raw)
        if "private_key" in sa_info and isinstance(sa_info["private_key"], str):
            sa_info["private_key"] = sa_info["private_key"].replace("\\n", "\n")

        creds = service_account.Credentials.from_service_account_info(
            sa_info,
            scopes=["https://www.googleapis.com/auth/drive.file"],
        )
        svc = build("drive", "v3", credentials=creds, cache_discovery=False)

        filt_clean = "".join(c if c.isalnum() or c in " _-" else "_" for c in str(athlete_filter or "").strip().lower()).strip()

        q_folders = (
            f"mimeType = 'application/vnd.google-apps.folder' "
            f"and '{folder_id}' in parents and trashed = false"
        )
        res_f = svc.files().list(
            q=q_folders,
            spaces="drive",
            fields="files(id, name)",
            supportsAllDrives=True,
            includeItemsFromAllDrives=True,
        ).execute()

        for fld in res_f.get("files", []):
            fld_name = str(fld.get("name", "")).strip()
            fld_norm = "".join(c if c.isalnum() or c in " _-" else "_" for c in fld_name.lower()).strip()
            if filt_clean and fld_norm != filt_clean:
                continue
            q_files = (
                f"'{fld['id']}' in parents and trashed = false "
                f"and mimeType != 'application/vnd.google-apps.folder'"
            )
            res_files = svc.files().list(
                q=q_files,
                spaces="drive",
                fields="files(id, name, webViewLink, createdTime, mimeType)",
                orderBy="createdTime desc",
                supportsAllDrives=True,
                includeItemsFromAllDrives=True,
            ).execute()
            for fobj in res_files.get("files", []):
                items.append({
                    "atleta": fld_name or "atleta",
                    "name": fobj.get("name", "file"),
                    "id": fobj.get("id", ""),
                    "url": fobj.get("webViewLink", ""),
                    "created": fobj.get("createdTime", ""),
                })
    except Exception:
        pass
    return items


def _rp_salva_file_drive(file_bytes: bytes, filename: str, athlete_name: str, mime_type: str = ""):
    try:
        folder_id = str(st.secrets.get("DRIVE_FOLDER_ID", "")).strip()
        sa_raw = st.secrets.get("gcp_service_account", None)
        if not folder_id or not sa_raw:
            return False, "DRIVE_FOLDER_ID o gcp_service_account non configurati in st.secrets"
        from google.oauth2 import service_account
        from googleapiclient.discovery import build
        from googleapiclient.http import MediaIoBaseUpload
        import io

        sa_info = dict(sa_raw)
        if "private_key" in sa_info and isinstance(sa_info["private_key"], str):
            sa_info["private_key"] = sa_info["private_key"].replace("\\n", "\n")

        creds = service_account.Credentials.from_service_account_info(
            sa_info,
            scopes=["https://www.googleapis.com/auth/drive.file"],
        )
        svc = build("drive", "v3", credentials=creds, cache_discovery=False)

        ath_clean = "".join(c if c.isalnum() or c in " _-" else "_" for c in str(athlete_name).strip()).strip() or "atleta"
        ath_q_name = ath_clean.replace("'", "\\'")
        q = (
            f"name = '{ath_q_name}' and mimeType = 'application/vnd.google-apps.folder' "
            f"and '{folder_id}' in parents and trashed = false"
        )
        res = svc.files().list(
            q=q,
            spaces="drive",
            fields="files(id, name)",
            supportsAllDrives=True,
            includeItemsFromAllDrives=True,
        ).execute()
        files_found = res.get("files", [])
        if files_found:
            target_parent = files_found[0]["id"]
        else:
            meta_folder = {
                "name": ath_clean,
                "mimeType": "application/vnd.google-apps.folder",
                "parents": [folder_id],
            }
            created_folder = svc.files().create(
                body=meta_folder,
                fields="id",
                supportsAllDrives=True,
            ).execute()
            target_parent = created_folder["id"]

        safe_name = "".join(c if c.isalnum() or c in "._- " else "_" for c in str(filename).strip()) or "allegato.bin"
        meta_file = {"name": safe_name, "parents": [target_parent]}
        media = MediaIoBaseUpload(
            io.BytesIO(file_bytes),
            mimetype=(mime_type or "application/octet-stream"),
            resumable=False,
        )
        uploaded = svc.files().create(
            body=meta_file,
            media_body=media,
            fields="id, webViewLink",
            supportsAllDrives=True,
        ).execute()
        return True, uploaded.get("webViewLink") or uploaded.get("id", "OK")
    except Exception as _e_drv:
        return False, str(_e_drv)

def _elimina_file_sicuro(target: Path) -> tuple[bool, str]:
    try:
        if not target.exists():
            return False, "File già rimosso o non trovato."
        try:
            target.chmod(0o666)
        except Exception:
            pass
        target.unlink()
        return True, ""
    except Exception as exc:
        return False, f"Impossibile eliminare {target.name}: {exc}"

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
            max-width: 900px;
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
        .rp-session-box {
            background: rgba(255, 255, 255, 0.02);
            border: 1px solid rgba(255, 255, 255, 0.1);
            border-radius: 14px;
            padding: 16px 18px;
            margin: 12px 0 16px 0;
        }
        .rp-session-header {
            display: flex;
            flex-wrap: wrap;
            justify-content: space-between;
            align-items: center;
            gap: 8px;
            border-bottom: 1px solid rgba(255, 255, 255, 0.08);
            padding-bottom: 10px;
            margin-bottom: 12px;
        }
        .rp-exercise-row {
            background: rgba(255, 255, 255, 0.025);
            border-left: 3px solid rgba(251, 113, 133, 0.75);
            border-radius: 8px;
            padding: 10px 14px;
            margin-bottom: 10px;
        }
        .rp-set-chip {
            display: inline-block;
            background: rgba(255, 255, 255, 0.05);
            border: 1px solid rgba(255, 255, 255, 0.1);
            border-radius: 8px;
            padding: 4px 9px;
            margin: 3px 6px 3px 0;
            font-size: 0.86rem;
        }
        .rp-card-soft {
            background: rgba(255, 255, 255, 0.02);
            border: 1px solid rgba(255, 255, 255, 0.08);
            border-radius: 12px;
            padding: 14px 16px;
            margin: 10px 0 14px 0;
        }
        .rp-promo {
            background: linear-gradient(135deg, rgba(225, 29, 72, 0.14), rgba(255, 255, 255, 0.02));
            border: 1px solid rgba(225, 29, 72, 0.38);
            border-radius: 12px;
            padding: 14px 16px;
            margin: 12px 0 14px 0;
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


from gsheets_db import gsheets_attivo, leggi_tabella, salva_tabella


@st.cache_data(show_spinner=False)
def _calcola_pacchetto_atleta(
    atleta: str,
    giorni_sett: int,
    df_dati: pd.DataFrame,
    df_diario: pd.DataFrame,
    df_profilo: pd.DataFrame,
    df_scheda: pd.DataFrame,
    df_macros: pd.DataFrame,
) -> dict:
    ath = str(atleta).strip().lower()

    def _filtra(df: pd.DataFrame, col: str = "Atleta") -> pd.DataFrame:
        if df is None or df.empty or col not in df.columns:
            return pd.DataFrame()
        m = df[col].astype(str).str.strip().str.lower() == ath
        return df[m].copy()

    d_ath = _filtra(df_dati)
    di_ath = _filtra(df_diario)
    p_ath = _filtra(df_profilo)
    s_ath = _filtra(df_scheda)
    m_ath = _filtra(df_macros)

    tonnellaggio_tot = 0.0
    if not d_ath.empty and {"Carico", "Ripetizioni"}.issubset(d_ath.columns):
        car = pd.to_numeric(d_ath["Carico"], errors="coerce").fillna(0.0)
        rip = pd.to_numeric(d_ath["Ripetizioni"], errors="coerce").fillna(0.0)
        tonnellaggio_tot = float((car * rip).sum())

    return {
        "dati": d_ath,
        "diario": di_ath,
        "profilo": p_ath,
        "scheda": s_ath,
        "macros": m_ath,
        "giorni_sett": int(giorni_sett or 4),
        "tonnellaggio_tot": tonnellaggio_tot,
    }


_GS_SYNC_LOCKS: dict[str, "threading.Lock"] = {}


def _sync_gs_background(df_snap: pd.DataFrame, percorso: str):
    import threading
    lock = _GS_SYNC_LOCKS.setdefault(str(percorso), threading.Lock())
    with lock:
        try:
            salva_tabella(df_snap, percorso)
        except Exception as e:
            print(f"[WARN] Sync Google Sheets ({percorso}) fallita: {e}")


def salva_csv_sicuro(df: pd.DataFrame, percorso: str, sync: bool | None = None):
    import threading
    _nome_f = Path(str(percorso)).name
    for _k in list(st.session_state.keys()):
        if isinstance(_k, str) and (
            (_k.startswith("__df_norm_") and _nome_f in _k)
            or (_k.startswith("__gs_cache_") and Path(_nome_f).stem in _k)
        ):
            st.session_state.pop(_k, None)
    cartella = os.path.dirname(os.path.abspath(percorso))
    if cartella and not os.path.exists(cartella):
        os.makedirs(cartella, exist_ok=True)
    tmp_path = f"{percorso}.tmp.{secrets.token_hex(6)}"
    df.to_csv(tmp_path, index=False)
    os.replace(tmp_path, percorso)
    st.session_state.pop("__gs_cache_carichi_atleti", None)
    # Sync sincrona per scheda/macros/utenti (modifiche coach), asincrona per carichi frequenti
    _do_sync = sync if sync is not None else (_nome_f != Path(str(globals().get("FILE_DATI", "carichi_atleti.csv"))).name)
    if _do_sync:
        lock = _GS_SYNC_LOCKS.setdefault(str(percorso), threading.Lock())
        with lock:
            try:
                salva_tabella(df, percorso)
            except Exception as e:
                st.warning(f"Sync Google Sheets ({percorso}) fallita: {e}")
    else:
        threading.Thread(
            target=_sync_gs_background,
            args=(df.copy(), percorso),
            daemon=True,
        ).start()


# === HELPER CSV CACHED ===
@st.cache_data(show_spinner=False)
def _leggi_csv_cached(percorso: str, mtime: float, dtype_str: bool = False) -> pd.DataFrame:
    if dtype_str:
        return pd.read_csv(percorso, dtype=str, keep_default_na=False)
    return pd.read_csv(percorso)

def carica_csv_veloce(percorso: str, dtype_str: bool = False, colonne_fallback: list[str] | None = None) -> pd.DataFrame:
    path_obj = Path(percorso)
    if not path_obj.exists():
        return pd.DataFrame(columns=colonne_fallback or [])
    try:
        mtime = path_obj.stat().st_mtime
        return _leggi_csv_cached(str(path_obj), mtime, dtype_str).copy()
    except (OSError, pd.errors.EmptyDataError, pd.errors.ParserError) as exc:
        st.warning(f"Errore lettura CSV '{percorso}': {exc}")
        return pd.DataFrame(columns=colonne_fallback or [])

def hash_pin_sicuro(pin: str) -> str:
    salt = secrets.token_hex(16)
    dk = hashlib.pbkdf2_hmac(
        "sha256", pin.encode("utf-8"), salt.encode("utf-8"), 120_000
    )
    return f"pbkdf2${salt}${dk.hex()}"


def verifica_pin(pin_inserito: str, stored_hash: str) -> bool:
    if not stored_hash:
        return False
    if stored_hash.startswith("pbkdf2$"):
        parts = stored_hash.split("$")
        if len(parts) != 3:
            return False
        _, salt, expected_hex = parts
        dk = hashlib.pbkdf2_hmac(
            "sha256", pin_inserito.encode("utf-8"), salt.encode("utf-8"), 120_000
        )
        return hmac.compare_digest(dk.hex(), expected_hex)
    legacy_hash = hashlib.sha256(pin_inserito.encode("utf-8")).hexdigest()
    return hmac.compare_digest(legacy_hash, stored_hash)


def genera_auth_token(username: str, pin_hash: str) -> str:
    chiave = f"rp-coaching-session::{pin_hash}".encode("utf-8")
    return hmac.new(
        chiave, username.strip().lower().encode("utf-8"), hashlib.sha256
    ).hexdigest()


def verifica_auth_token(username: str, token: str, df_utenti: pd.DataFrame) -> bool:
    u = username.strip().lower()
    if not u or not token:
        return False
    riga = df_utenti[df_utenti["Username"] == u]
    if riga.empty:
        return False
    pin_hash = str(riga.iloc[0]["PinHash"])
    stato = str(riga.iloc[0]["Stato"]).strip().lower()
    scad = str(riga.iloc[0]["Scadenza"]).strip()
    if u not in COACH_USERS:
        if stato != "attivo" or scadenza_superata(scad):
            return False
    atteso = genera_auth_token(u, pin_hash)
    return hmac.compare_digest(token, atteso)


def imposta_sessione_persistente(username: str, df_utenti: pd.DataFrame):
    u = username.strip().lower()
    riga = df_utenti[df_utenti["Username"] == u]
    if riga.empty:
        return
    pin_hash = str(riga.iloc[0]["PinHash"])
    st.session_state.utente_loggato = u
    st.query_params["rp_u"] = u
    st.query_params["rp_t"] = genera_auth_token(u, pin_hash)



def forza_refresh_dati() -> None:
    try:
        from gsheets_db import _scarica_tab_remota
        _scarica_tab_remota.clear()
    except Exception:
        pass
    for k in list(st.session_state.keys()):
        if k.startswith("__gs_cache_") or k.startswith("__df_norm_"):
            st.session_state.pop(k, None)
    st.session_state.pop("__df_carichi_live", None)
    st.rerun()


def pulisci_sessione_persistente():
    st.session_state.utente_loggato = None
    for k in ["rp_u", "rp_t"]:
        if k in st.query_params:
            del st.query_params[k]


def scadenza_superata(scadenza_str: str) -> bool:
    s = str(scadenza_str).strip()
    if not s:
        return False
    try:
        dt_scad = datetime.date.fromisoformat(s[:10])
        return datetime.date.today() > dt_scad
    except Exception:
        return False


def calcola_1rm(peso, reps) -> float:
    p = pd.to_numeric(peso, errors="coerce")
    r = pd.to_numeric(reps, errors="coerce")
    if pd.isna(p) or pd.isna(r) or p <= 0 or r <= 0:
        return 0.0
    if r == 1:
        return round(float(p), 1)
    return round(float(p * (1.0 + r / 30.0)), 1)


def opzioni_sessioni_da_giorni(giorni_sett: int) -> list[str]:
    g = max(1, min(10, int(giorni_sett)))
    n_rotazione = max(g, 10)
    base = [f"Giorno {i}" for i in range(1, n_rotazione + 1)] + [
        "Upper",
        "Lower",
        "Push",
        "Pull",
        "Legs",
        "Full Body",
    ]
    return base + ["Sessione Personalizzata..."]


def suggerisci_sessione_successiva(
    df_atleta: pd.DataFrame,
    data_str: str,
    giorni_sett: int,
    opzioni: list[str],
) -> tuple[str, int]:
    g_max = max(1, min(7, int(giorni_sett)))
    valide = [o for o in opzioni if o != "Sessione Personalizzata..."]
    if not valide:
        return "Giorno 1", 0

    if df_atleta is None or df_atleta.empty:
        return valide[0], 0

    ordinato = df_atleta.sort_values(by=["Data", "Sessione"])
    date_uniche = sorted(
        {str(d).strip()[:10] for d in ordinato["Data"].dropna() if str(d).strip()}
    )
    if str(data_str).strip()[:10] in date_uniche:
        idx_giorno = date_uniche.index(str(data_str).strip()[:10]) + 1
        num_giorno = ((idx_giorno - 1) % g_max) + 1
    else:
        num_giorno = (len(date_uniche) % g_max) + 1

    ultima_sess = str(ordinato.iloc[-1]["Sessione"]).strip().lower()
    if "lower" in ultima_sess:
        for cand in ["Upper", f"Giorno {num_giorno}"]:
            if cand in valide:
                return cand, valide.index(cand)
    elif "upper" in ultima_sess:
        for cand in ["Lower", f"Giorno {num_giorno}"]:
            if cand in valide:
                return cand, valide.index(cand)
    elif "push" in ultima_sess:
        for cand in ["Pull", f"Giorno {num_giorno}"]:
            if cand in valide:
                return cand, valide.index(cand)
    elif "pull" in ultima_sess:
        for cand in ["Legs", f"Giorno {num_giorno}"]:
            if cand in valide:
                return cand, valide.index(cand)

    giorno_lbl = f"Giorno {num_giorno}"
    if giorno_lbl in valide:
        return giorno_lbl, valide.index(giorno_lbl)
    return valide[0], 0


def _classifica_gruppo_muscolare(nome_es: str) -> str:
    txt = str(nome_es or "").lower()
    if any(k in txt for k in ("alzate laterali", "lento", "military", "spinte spalle", "shoulder", "deltoidi", "alzate frontali", "posteriori", "arnold")):
        return "Spalle"
    if any(k in txt for k in ("panca", "chest press", "croci", "pectoral", "spinte panca", "dip petto", "push up", "piegamenti")):
        return "Petto"
    if any(k in txt for k in ("lat machine", "trazioni", "rematore", "pulley", "row", "stacco", "dorso", "pullover")):
        return "Dorso"
    if any(k in txt for k in ("squat", "leg press", "pressa", "affondi", "leg extension", "leg curl", "stacchi rumeni", "rdl", "hip thrust", "polpacci", "calf")):
        return "Gambe"
    if any(k in txt for k in ("curl", "bicipiti", "hammer")):
        return "Bicipiti"
    if any(k in txt for k in ("french", "tricipiti", "pushdown", "estensioni tricipiti")):
        return "Tricipiti"
    if any(k in txt for k in ("crunch", "plank", "addominali", "abs", "core")):
        return "Addome / Core"
    return "Altro"


def calcola_settimana_atleta(
    data_str: str,
    giorni_sett: int = 4,
    date_riferimento: list[str] | None = None,
) -> str:
    target_iso = str(data_str or "").strip()[:10]
    try:
        dt = datetime.date.fromisoformat(target_iso)
    except Exception:
        dt = datetime.date.today()

    primo_mese = dt.replace(day=1)
    # Quanti giorni restano fino alla fine della prima settimana (domenica = weekday 6)
    giorni_prima_sett = 6 - primo_mese.weekday()
    if dt.day <= (giorni_prima_sett + 1):
        num_settimana = 1
    else:
        giorni_dopo = dt.day - (giorni_prima_sett + 1)
        num_settimana = 2 + ((giorni_dopo - 1) // 7)
    return f"Settimana {num_settimana}"


def _barra_scadenza_abbonamento(scadenza_str: str, nota_str: str, per_coach: bool = False, atleta_nome: str = ""):
    scad = str(scadenza_str or "").strip()[:10]
    nota = str(nota_str or "").strip()
    if not scad:
        if per_coach:
            st.caption(f"Abbonamento {atleta_nome}: nessuna data impostata")
        return

    try:
        dt_scad = datetime.date.fromisoformat(scad)
    except Exception:
        return

    oggi = datetime.date.today()
    gg_fmt = dt_scad.strftime("%d/%m/%Y")
    prefisso = f"{atleta_nome} · " if (per_coach and atleta_nome) else ""

    if dt_scad < oggi:
        titolo = f"⛔ {prefisso}Abbonamento scaduto il {gg_fmt} (rinnovo previsto entro {gg_fmt})"
        colore_bordo = "#dc2626"
        colore_bg = "rgba(220, 38, 38, 0.16)"
        perc = 100
    else:
        giorni_rest = (dt_scad - oggi).days
        titolo = f"⏳ {prefisso}Abbonamento scadrà il {gg_fmt} (tra {giorni_rest} gg)"
        colore_bordo = "#eab308" if giorni_rest <= 7 else "#22c55e"
        colore_bg = "rgba(234, 179, 8, 0.16)" if giorni_rest <= 7 else "rgba(34, 197, 94, 0.16)"
        perc = max(12, min(100, int(((30 - min(30, giorni_rest)) / 30) * 100)))

    nota_html = f"<div style='font-size:11px; opacity:0.85; margin-top:3px;'>Nota: {nota}</div>" if nota else ""
    st.markdown(
        f"""
        <div style="border:1px solid {colore_bordo}; background:{colore_bg}; border-radius:10px; padding:8px 12px; margin:6px 0 10px 0;">
            <div style="display:flex; justify-content:space-between; align-items:center; font-size:13px; font-weight:600;">
                <span>{titolo}</span>
            </div>
            <div style="width:100%; height:6px; background:rgba(255,255,255,0.14); border-radius:999px; overflow:hidden; margin-top:6px;">
                <div style="width:{perc}%; height:100%; background:{colore_bordo}; border-radius:999px;"></div>
            </div>
            {nota_html}
        </div>
        """,
        unsafe_allow_html=True,
    )



COACH_PROFILE_FILE = Path("coach_profilo.json")
COACH_PROFILE_SHEET = "coach_profilo.csv"

def _comprimi_avatar_per_gsheets(b64_str: str, max_len: int = 44000) -> str:
    s = str(b64_str or "").strip()
    if not s or len(s) <= max_len:
        return s
    try:
        import base64, io
        from PIL import Image
        header = "data:image/jpeg;base64,"
        raw_b64 = s.split(",", 1)[1] if "," in s else s
        img = Image.open(io.BytesIO(base64.b64decode(raw_b64))).convert("RGB")
        for side in (220, 160, 128, 96):
            im_r = img.copy()
            im_r.thumbnail((side, side))
            for q in (78, 62, 48, 35):
                buf = io.BytesIO()
                im_r.save(buf, format="JPEG", quality=q, optimize=True)
                cand = header + base64.b64encode(buf.getvalue()).decode("ascii")
                if len(cand) <= max_len:
                    return cand
    except Exception:
        pass
    return s[:max_len]

def _carica_profilo_coach() -> dict:
    import json
    d = {
        "nome": "RP Coaching",
        "titolo": "Performance & Coaching",
        "bio": "Coaching personalizzato, programmazione e monitoraggio continuo.",
        "email": "coach@rpcoaching.it",
        "whatsapp": "393000000000",
        "instagram": "rpcoaching",
        "avatar_b64": "",
    }
    # 1. Prova prima da tabella dedicata su Google Sheets (sopravvive ai riavvii del container)
    try:
        if gsheets_attivo():
            _df_cp = leggi_tabella(COACH_PROFILE_SHEET)
            if _df_cp is not None and not _df_cp.empty:
                _r = _df_cp.iloc[0]
                for k in list(d.keys()):
                    if k in _df_cp.columns and pd.notna(_r[k]):
                        val = str(_r[k]).strip()
                        if val:
                            d[k] = val
    except Exception:
        pass

    # 2. Integra eventuale riga __coach_profilo__ da df_utenti / utenti.csv
    try:
        _df_u = globals().get("df_utenti")
        if (_df_u is None or _df_u.empty) and gsheets_attivo():
            _df_u = leggi_tabella(globals().get("FILE_UTENTI", "utenti.csv"))
        if _df_u is not None and not _df_u.empty and "Username" in _df_u.columns:
            _m = _df_u["Username"].astype(str).str.strip().str.lower() == "__coach_profilo__"
            if _m.any():
                _row = _df_u[_m].iloc[0]
                _raw_json = str(_row.get("Note", "") or "").strip()
                if _raw_json.startswith("{"):
                    loaded_gs = json.loads(_raw_json)
                    if isinstance(loaded_gs, dict):
                        for k, v in loaded_gs.items():
                            if v is not None and str(v).strip() and (k not in d or d[k] in {"", "RP Coaching", "Performance & Coaching", "Coaching personalizzato, programmazione e monitoraggio continuo.", "coach@rpcoaching.it", "393000000000", "rpcoaching"}):
                                d[k] = str(v).strip()
                if not d.get("avatar_b64") and "Avatar" in _df_u.columns and str(_row.get("Avatar", "") or "").strip():
                    d["avatar_b64"] = str(_row.get("Avatar", "")).strip()
    except Exception:
        pass

    # 3. Fallback / cache su file locale
    if COACH_PROFILE_FILE.exists():
        try:
            loaded = json.loads(COACH_PROFILE_FILE.read_text(encoding="utf-8"))
            if isinstance(loaded, dict):
                for k, v in loaded.items():
                    if v is not None and str(v).strip() and not str(d.get(k, "")).strip():
                        d[k] = str(v).strip()
        except Exception:
            pass
    try:
        COACH_PROFILE_FILE.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
    except Exception:
        pass
    return d

def _salva_profilo_coach(data: dict) -> None:
    import json
    av_sicuro = _comprimi_avatar_per_gsheets(data.get("avatar_b64", ""))
    clean_data = {
        "nome": str(data.get("nome", "RP Coaching") or "RP Coaching").strip(),
        "titolo": str(data.get("titolo", "Performance & Coaching") or "Performance & Coaching").strip(),
        "bio": str(data.get("bio", "") or "").strip(),
        "email": str(data.get("email", "") or "").strip(),
        "whatsapp": str(data.get("whatsapp", "") or "").strip(),
        "instagram": str(data.get("instagram", "") or "").strip(),
        "avatar_b64": av_sicuro,
    }
    try:
        COACH_PROFILE_FILE.write_text(json.dumps(clean_data, ensure_ascii=False, indent=2), encoding="utf-8")
    except Exception:
        pass

    # Salva direttamente su tabella dedicata Google Sheets
    try:
        if gsheets_attivo():
            salva_tabella(COACH_PROFILE_SHEET, pd.DataFrame([clean_data]))
    except Exception:
        pass

    # Mantieni sincronizzata anche la riga __coach_profilo__ su utenti.csv / Google Sheets
    try:
        _f_u = globals().get("FILE_UTENTI", "utenti.csv")
        _df_u = globals().get("df_utenti")
        if (_df_u is None or _df_u.empty) and gsheets_attivo():
            _df_u = leggi_tabella(_f_u)
        if _df_u is not None and "Username" in _df_u.columns:
            _data_meta = {k: v for k, v in clean_data.items() if k != "avatar_b64"}
            _meta_str = json.dumps(_data_meta, ensure_ascii=False)
            _m = _df_u["Username"].astype(str).str.strip().str.lower() == "__coach_profilo__"
            if _m.any():
                _idx = _df_u[_m].index[0]
            else:
                _new_row = {c: "" for c in _df_u.columns}
                _new_row["Username"] = "__coach_profilo__"
                if "Ruolo" in _df_u.columns:
                    _new_row["Ruolo"] = "coach"
                _df_u.loc[len(_df_u)] = _new_row
                _idx = _df_u.index[-1]
            if "Note" not in _df_u.columns:
                _df_u["Note"] = ""
            if "Avatar" not in _df_u.columns:
                _df_u["Avatar"] = ""
            _df_u.at[_idx, "Note"] = _meta_str
            _df_u.at[_idx, "Avatar"] = av_sicuro
            salva_csv_sicuro(_df_u, _f_u)
            st.session_state.pop(f"__df_norm_{_f_u}", None)
    except Exception:
        pass

    try:
        st.cache_data.clear()
    except Exception:
        pass
    return df_dati, df_diario, df_profilo

def grafico_mobile_pulito(serie_or_df, y_col: str, titolo_y: str):
    if hasattr(serie_or_df, "empty") and serie_or_df.empty:
        return
    if hasattr(serie_or_df, "reset_index") and not isinstance(serie_or_df, pd.DataFrame):
        df_g = serie_or_df.reset_index()
        x_col = df_g.columns[0]
        y_c = df_g.columns[1]
    else:
        df_g = serie_or_df.copy()
        x_col = "Data"
        y_c = y_col
    df_g[y_c] = pd.to_numeric(df_g[y_c], errors="coerce")
    df_g = df_g.dropna(subset=[y_c]).copy()
    if len(df_g) < 2:
        return
    y_min = float(df_g[y_c].min())
    y_max = float(df_g[y_c].max())
    margine = max((y_max - y_min) * 0.15, 2.0)
    dominio = [round(max(0.0, y_min - margine), 1), round(y_max + margine, 1)]
    import altair as alt
    chart = (
        alt.Chart(df_g)
        .mark_line(point=True, strokeWidth=2.5)
        .encode(
            x=alt.X(f"{x_col}:N", title="Data", axis=alt.Axis(labelAngle=-25)),
            y=alt.Y(f"{y_c}:Q", title=titolo_y, scale=alt.Scale(domain=dominio, zero=False)),
            tooltip=alt.value(None),
        )
        .properties(height=210)
        .configure_view(strokeWidth=0)
    )
    st.altair_chart(chart, use_container_width=True)



def _next_run_seq(b: str) -> int:
    try:
        from streamlit.runtime.scriptrunner import get_script_run_ctx
        rid = getattr(get_script_run_ctx(), 'id', 'run')
    except Exception:
        rid = 'run'
    m = st.session_state.get('_wf_run_seq_store')
    if not isinstance(m, dict) or m.get('_rid') != rid:
        m = {'_rid': rid}
        st.session_state['_wf_run_seq_store'] = m
    v = int(m.get(b, 0)) + 1
    m[b] = v
    return v

def _slug_k(val: str) -> str:
    return re.sub(r"[^a-zA-Z0-9_]+", "_", str(val or "").strip()).strip("_") or "item"

def render_allenamento_leggibile(
    df_serie: pd.DataFrame,
    df_diario_sub: pd.DataFrame | None = None,
    df_scheda_sub: pd.DataFrame | None = None,
    consenti_modifica: bool = False,
    df_dati_full: pd.DataFrame | None = None,
    df_diario_full: pd.DataFrame | None = None,
    df_profilo_full: pd.DataFrame | None = None,
    giorni_sett_atleta: int = 4,
    scope_key: str = "view",
):
    if df_serie.empty:
        st.info("Nessun allenamento trovato con i filtri selezionati.")
        return

    _df_ord = df_serie.copy()
    _df_ord["_orig_pos"] = range(len(_df_ord))
    _ord_scheda_map = {}
    if df_scheda_sub is not None and not df_scheda_sub.empty and "Esercizio" in df_scheda_sub.columns:
        _sc_tmp = df_scheda_sub.copy()
        _sc_tmp["_ord_num"] = pd.to_numeric(_sc_tmp.get("Ordine", 9999), errors="coerce").fillna(9999)
        for _idx_s, _r_s in _sc_tmp.sort_values(by=["_ord_num"]).iterrows():
            _k_es = str(_r_s.get("Esercizio", "")).strip().lower()
            if _k_es and _k_es not in _ord_scheda_map:
                _ord_scheda_map[_k_es] = float(_r_s["_ord_num"])
    _df_ord["_ord_es"] = _df_ord["Esercizio"].astype(str).str.strip().str.lower().map(
        lambda k: _ord_scheda_map.get(k, 9999.0)
    )
    ordinato = _df_ord.sort_values(
        by=["Data", "Sessione", "_ord_es", "_orig_pos", "N_Serie"],
        ascending=[False, True, True, True, True],
    )

    for (data_g, sett_g, sess_g), grp_sess in ordinato.groupby(
        ["Data", "Settimana", "Sessione"], sort=False
    ):
        vol_sess = (
            (pd.to_numeric(grp_sess["Peso (kg)"].astype("string").str.replace(",", ".", regex=False), errors="coerce").fillna(0.0) * pd.to_numeric(grp_sess["Serie"].astype("string").str.replace(",", ".", regex=False), errors="coerce").fillna(0.0) * pd.to_numeric(grp_sess["Ripetizioni"].astype("string").str.replace(",", ".", regex=False), errors="coerce").fillna(0.0))
        ).sum()
        num_ser_sess = len(grp_sess)
        num_es_sess = grp_sess["Esercizio"].nunique()

        fb_riga = None
        if df_diario_sub is not None and not df_diario_sub.empty:
            match_fb = df_diario_sub[
                (df_diario_sub["Data"] == data_g)
                & (df_diario_sub["Sessione"] == sess_g)
            ]
            if match_fb.empty:
                match_fb = df_diario_sub[df_diario_sub["Data"] == data_g]
            if not match_fb.empty:
                fb_riga = match_fb.iloc[-1]

        fb_html = ""
        if fb_riga is not None:
            nota_txt = str(fb_riga["Note Coach"]).strip() or "Nessuna nota aggiuntiva"
            fb_html = (
                '<div style="margin-top:10px;padding-top:10px;border-top:1px dashed rgba(255,255,255,0.1);font-size:0.88rem;">'
                f'<strong>Check sessione:</strong> Voto <strong>{fb_riga["Voto Allenamento"]}/10</strong> · '
                f'Fatica <strong>{fb_riga["Fatica"]}/10</strong> · Stress <strong>{fb_riga["Stress"]}/10</strong> · '
                f'Sonno <strong>{fb_riga["Sonno"]}/10</strong><br/>'
                f'<span style="opacity:0.85;">Note: {nota_txt}</span></div>'
            )

        righe_esercizi_html = []
        for es_nome, grp_es in grp_sess.groupby("Esercizio", sort=False):
            grp_es = grp_es.sort_values(by="N_Serie")
            vol_es = (
                (pd.to_numeric(grp_es["Peso (kg)"].astype("string").fillna("0").str.replace(",", ".", regex=False).str.strip(), errors="coerce").fillna(0.0) * pd.to_numeric(grp_es["Serie"].astype("string").fillna("0").str.replace(",", ".", regex=False).str.strip(), errors="coerce").fillna(0.0) * pd.to_numeric(grp_es["Ripetizioni"].astype("string").fillna("0").str.replace(",", ".", regex=False).str.strip(), errors="coerce").fillna(0.0))
            ).sum()
            max_1rm_es = grp_es["1RM Stimato (kg)"].max()
            max_peso_es = grp_es["Peso (kg)"].max()

            target_html = ""
            if df_scheda_sub is not None and not df_scheda_sub.empty:
                _es_norm = str(es_nome).strip().lower()
                _sess_norm = str(sess_g).strip().lower()
                _s_es = df_scheda_sub["Esercizio"].astype(str).str.strip().str.lower()
                _s_sess = df_scheda_sub["Sessione"].astype(str).str.strip().str.lower()
                match_sch = df_scheda_sub[(_s_es == _es_norm) & (_s_sess == _sess_norm)]
                if match_sch.empty:
                    match_sch = df_scheda_sub[_s_es == _es_norm]
                if not match_sch.empty:
                    r_s = match_sch.iloc[0]
                    target_html = (
                        ' <span style="opacity:0.72;font-size:0.82rem;">'
                        f'[Target: {r_s["Serie Target"]}x{r_s["Ripetizioni Target"]} · {r_s["RPE / Recupero"]}]</span>'
                    )

            chips = []
            note_serie = []
            for _, s_row in grp_es.iterrows():
                _n_num = pd.to_numeric(str(s_row.get("N_Serie", 0) or "0").replace(",", ".").strip(), errors="coerce")
                n_serie_val = int(float(_n_num)) if pd.notna(_n_num) else 0
                _p_num = pd.to_numeric(str(s_row.get("Peso (kg)", 0) or "0").replace(",", ".").strip(), errors="coerce")
                peso_val = float(_p_num) if pd.notna(_p_num) else 0.0
                _r_num = pd.to_numeric(str(s_row.get("Ripetizioni", 0) or "0").replace(",", ".").strip(), errors="coerce")
                rip_val = int(float(_r_num)) if pd.notna(_r_num) else 0
                rpe_short = str(s_row["RPE / RIR"]).split("(")[0].strip()
                chips.append(
                    '<span class="rp-set-chip">'
                    f'<strong>S{n_serie_val}</strong>: {peso_val:g} kg x {rip_val} rip'
                    f' <span style="opacity:0.75;">({rpe_short})</span>'
                    '</span>'
                )
                if str(s_row["Note"]).strip():
                    note_serie.append(
                        f'S{n_serie_val}: {str(s_row["Note"]).strip()}'
                    )

            note_html = ""
            if note_serie:
                note_html = (
                    '<div style="margin-top:6px;font-size:0.84rem;color:#fda4af;">'
                    "Note: " + " | ".join(note_serie) + "</div>"
                )

            _mp_num = pd.to_numeric(str(max_peso_es).replace(",", ".").strip(), errors="coerce") if not isinstance(max_peso_es, (int, float)) else pd.to_numeric(max_peso_es, errors="coerce")
            max_peso_es = float(_mp_num) if pd.notna(_mp_num) else 0.0
            _m1_num = pd.to_numeric(str(max_1rm_es).replace(",", ".").strip(), errors="coerce") if not isinstance(max_1rm_es, (int, float)) else pd.to_numeric(max_1rm_es, errors="coerce")
            max_1rm_es = float(_m1_num) if pd.notna(_m1_num) else 0.0
            _vl_num = pd.to_numeric(str(vol_es).replace(",", ".").strip(), errors="coerce") if not isinstance(vol_es, (int, float)) else pd.to_numeric(vol_es, errors="coerce")
            vol_es = float(_vl_num) if pd.notna(_vl_num) else 0.0
            stats_es = (
                f"{len(grp_es)} serie · Max {max_peso_es:g} kg · "
                f"1RM ~{max_1rm_es:g} kg · Vol {vol_es:,.0f} kg"
            )

            righe_esercizi_html.append(
                '<div class="rp-exercise-row">'
                '<div style="display:flex;justify-content:space-between;flex-wrap:wrap;gap:6px;">'
                f'<div><strong>{es_nome}</strong>{target_html}</div>'
                f'<div style="font-size:0.84rem;opacity:0.85;">{stats_es}</div>'
                "</div>"
                f'<div style="margin-top:6px;">{"".join(chips)}</div>'
                f"{note_html}"
                "</div>"
            )

        st.markdown(
            '<div class="rp-session-box">'
            '<div class="rp-session-header">'
            "<div>"
            f'<span class="rp-hero-badge" style="margin-bottom:4px;">{sett_g} · {data_g}</span><br/>'
            f'<strong style="font-size:1.08rem;">{sess_g}</strong>'
            "</div>"
            '<div style="text-align:right;font-size:0.86rem;opacity:0.88;">'
            f"<strong>{num_es_sess}</strong> esercizi · <strong>{num_ser_sess}</strong> serie<br/>"
            f"Volume sessione: <strong>{vol_sess:,.0f} kg</strong>"
            "</div>"
            "</div>"
            f'{"".join(righe_esercizi_html)}'
            f"{fb_html}"
            "</div>",
            unsafe_allow_html=True,
        )

        if consenti_modifica and df_dati_full is not None and not df_dati_full.empty:
            _ath_sess = str(grp_sess.iloc[0]["Atleta"]).strip().lower()
            for _es_n, _grp_e in grp_sess.groupby("Esercizio", sort=False):
                _grp_e_ord = _grp_e.sort_values(by="N_Serie")
                _slug_k = re.sub(r"[^a-zA-Z0-9_]+", "_", f"{scope_key}_{_ath_sess}_{data_g}_{sess_g}_{_es_n}").strip("_")
                with st.expander(f"✏️ Modifica / Elimina serie · {_es_n}", expanded=False):
                    _mappa_ser = {}
                    for _, _sr in _grp_e_ord.iterrows():
                        _lbl_s = (
                            f"S{(int(float(pd.to_numeric(str(_sr.get("N_Serie", 0) or "0").replace(",", ".").strip(), errors="coerce"))) if pd.notna(pd.to_numeric(str(_sr.get("N_Serie", 0) or "0").replace(",", ".").strip(), errors="coerce")) else 0)}: {float(pd.to_numeric(str(_sr.get("Peso (kg)", 0) or "0").replace(",", ".").strip(), errors="coerce") if pd.notna(pd.to_numeric(str(_sr.get("Peso (kg)", 0) or "0").replace(",", ".").strip(), errors="coerce")) else 0.0):g} kg × "
                            f"{(int(float(pd.to_numeric(str(_sr.get("Ripetizioni", 0) or "0").replace(",", ".").strip(), errors="coerce"))) if pd.notna(pd.to_numeric(str(_sr.get("Ripetizioni", 0) or "0").replace(",", ".").strip(), errors="coerce")) else 0)} rip ({_sr['RPE / RIR']})"
                        )
                        _mappa_ser[_lbl_s] = (int(float(pd.to_numeric(str(_sr.get("N_Serie", 0) or "0").replace(",", ".").strip(), errors="coerce"))) if pd.notna(pd.to_numeric(str(_sr.get("N_Serie", 0) or "0").replace(",", ".").strip(), errors="coerce")) else 0)
                    _sel_s_lbl = st.selectbox(
                        "Serie da modificare o eliminare",
                        list(_mappa_ser.keys()),
                        key=f"ed_sel_{_slug_k}",
                    )
                    _n_ser_target = _mappa_ser[_sel_s_lbl]
                    _mask_riga = (
                        (df_dati_full["Atleta"].astype(str).str.strip().str.lower() == _ath_sess)
                        & (df_dati_full["Data"].astype(str).str.strip().str.slice(0, 10) == str(data_g)[:10])
                        & (df_dati_full["Sessione"].astype(str).str.strip() == str(sess_g).strip())
                        & (df_dati_full["Esercizio"].astype(str).str.strip() == str(_es_n).strip())
                        & (pd.to_numeric(df_dati_full["N_Serie"], errors="coerce").fillna(0).astype(int) == int(_n_ser_target))
                    )
                    _idxs_match = df_dati_full.index[_mask_riga].tolist()
                    if _idxs_match:
                        _idx_r = _idxs_match[0]
                        _row_r = df_dati_full.loc[_idx_r]
                        _c1, _c2, _c3 = st.columns(3)
                        with _c1:
                            _nuovo_peso = st.number_input(
                                "Peso (kg)",
                                min_value=0.0,
                                step=0.5,
                                value=float(_row_r["Peso (kg)"]),
                                key=f"ed_p_{_slug_k}_{_n_ser_target}",
                            )
                        with _c2:
                            _k_rep_fix = f"ed_r_{_slug_k}_{_n_ser_target}"
                            if _k_rep_fix in st.session_state:
                                try:
                                    if int(float(st.session_state[_k_rep_fix])) < 1:
                                        st.session_state[_k_rep_fix] = 1
                                except Exception:
                                    st.session_state[_k_rep_fix] = 1
                            _nuove_reps = st.number_input(
                                "Ripetizioni",
                                min_value=1,
                                step=1,
                                value=max(1, int(float(int(_row_r["Ripetizioni"]) or 1))),
                                key=f"ed_r_{_slug_k}_{_n_ser_target}",
                            )
                        with _c3:
                            _rpe_att = str(_row_r["RPE / RIR"])
                            _rpe_idx_e = OPZIONI_RPE.index(_rpe_att) if _rpe_att in OPZIONI_RPE else 2
                            _nuovo_rpe = st.selectbox(
                                "RPE / RIR",
                                OPZIONI_RPE,
                                index=_rpe_idx_e,
                                key=f"ed_rpe_{_slug_k}_{_n_ser_target}",
                            )
                        _nuova_nota = st.text_input(
                            "Note serie",
                            value=str(_row_r["Note"]) if pd.notna(_row_r["Note"]) else "",
                            key=f"ed_n_{_slug_k}_{_n_ser_target}",
                        )
                    _mask_singola_ser = (
                        (df_dati_full["Atleta"].astype(str).str.strip().str.lower() == _ath_sess)
                        & (df_dati_full["Data"].astype(str).str.strip().str.slice(0, 10) == str(data_g)[:10])
                        & (df_dati_full["Sessione"].astype(str).str.strip() == str(sess_g).strip())
                        & (df_dati_full["Esercizio"].astype(str).str.strip() == str(_es_n).strip())
                        & (pd.to_numeric(df_dati_full["N_Serie"], errors="coerce").fillna(0).astype(int) == int(_n_ser_target))
                    )
                    if int(_mask_singola_ser.sum()) > 0 and st.button(
                        f"🗑️ Elimina serie S{_n_ser_target}",
                        key=f"del_sing_ser_{_slug_k}_{_n_ser_target}",
                        use_container_width=True,
                    ):
                        _df_rem_s = df_dati_full[~_mask_singola_ser].copy()
                        _mask_rest_es = (
                            (_df_rem_s["Atleta"].astype(str).str.strip().str.lower() == _ath_sess)
                            & (_df_rem_s["Data"].astype(str).str.strip().str.slice(0, 10) == str(data_g)[:10])
                            & (_df_rem_s["Sessione"].astype(str).str.strip() == str(sess_g).strip())
                            & (_df_rem_s["Esercizio"].astype(str).str.strip() == str(_es_n).strip())
                        )
                        if int(_mask_rest_es.sum()) > 0:
                            _sub_rest = (
                                _df_rem_s.loc[_mask_rest_es]
                                .assign(
                                    _ns_ord=pd.to_numeric(
                                        _df_rem_s.loc[_mask_rest_es, "N_Serie"], errors="coerce"
                                    ).fillna(9999)
                                )
                                .sort_values("_ns_ord")
                                .drop(columns=["_ns_ord"])
                            )
                            _df_rem_s["N_Serie"] = pd.to_numeric(_df_rem_s["N_Serie"], errors="coerce").astype("Int64")
                            _df_rem_s.loc[_sub_rest.index, "N_Serie"] = list(range(1, len(_sub_rest) + 1))
                        salva_csv_sicuro(_df_rem_s, FILE_DATI)
                        st.session_state.pop("__gs_cache_carichi_atleti", None)
                        st.rerun()
                    _mask_intero_es = (
                        (df_dati_full["Atleta"].astype(str).str.strip().str.lower() == _ath_sess)
                        & (df_dati_full["Data"].astype(str).str.strip().str.slice(0, 10) == str(data_g)[:10])
                        & (df_dati_full["Sessione"].astype(str).str.strip() == str(sess_g).strip())
                        & (df_dati_full["Esercizio"].astype(str).str.strip() == str(_es_n).strip())
                    )
                    _cnt_es_righe = int(_mask_intero_es.sum())
                    if _cnt_es_righe > 0 and st.button(
                        f"🗑️ Elimina intero esercizio ({_cnt_es_righe} serie)",
                        key=f"del_intero_es_{_slug_k}",
                        use_container_width=True,
                    ):
                        _df_new_es = df_dati_full[~_mask_intero_es].copy()
                        salva_csv_sicuro(_df_new_es, FILE_DATI)
                        st.session_state.pop("__gs_cache_carichi_atleti", None)
                        st.rerun()

                        _b_save, _b_del = st.columns(2)
                        with _b_save:
                            if st.button(
                                "💾 Salva modifica",
                                key=f"ed_btn_save_{_slug_k}_{_n_ser_target}",
                                use_container_width=True,
                            ):
                                _df_upd = df_dati_full.copy()
                                _df_upd["Peso (kg)"] = pd.to_numeric(_df_upd["Peso (kg)"].astype("string").str.replace(",", ".", regex=False).str.strip(), errors="coerce")
                                _np_num = pd.to_numeric(str(_nuovo_peso).replace(",", ".").strip(), errors="coerce")
                                _nuovo_peso = float(_np_num) if pd.notna(_np_num) else 0.0
                                _df_upd_num_cols = ["Peso (kg)", "Ripetizioni", "1RM Stimato (kg)", "Volume (kg)", "Serie", "N_Serie"]
                                for _c_num in _df_upd_num_cols:
                                    if _c_num in _df_upd.columns:
                                        _df_upd[_c_num] = pd.to_numeric(_df_upd[_c_num].astype("string").str.replace(",", ".", regex=False).str.strip(), errors="coerce")
                                _coerce_numeric_cols(_df_upd, ['Peso (kg)', 'Ripetizioni', '1RM Stimato (kg)', 'Volume (kg)', 'Serie', 'N_Serie'])
                                _df_upd.loc[_idx_r, "Peso (kg)"] = float(_nuovo_peso)
                                _df_upd["Ripetizioni"] = pd.to_numeric(_df_upd["Ripetizioni"].astype("string").str.replace(",", ".", regex=False).str.strip(), errors="coerce")
                                _nr_num = pd.to_numeric(str(_nuove_reps).replace(",", ".").strip(), errors="coerce")
                                _nuove_reps = int(float(_nr_num)) if pd.notna(_nr_num) else 0
                                _coerce_numeric_cols(_df_upd, ['Peso (kg)', 'Ripetizioni', '1RM Stimato (kg)', 'Volume (kg)', 'Serie', 'N_Serie'])
                                _df_upd.loc[_idx_r, "Ripetizioni"] = _nuove_reps
                                _df_upd.loc[_idx_r, "RPE / RIR"] = _nuovo_rpe
                                _df_upd.loc[_idx_r, "1RM Stimato (kg)"] = calcola_1rm(
                                    float(_nuovo_peso), int(_nuove_reps)
                                )
                                _df_upd.loc[_idx_r, "Note"] = _nuova_nota.strip()
                                _di_u = df_diario_full.copy() if df_diario_full is not None else pd.DataFrame(columns=COLONNE_DIARIO)
                                _pr_u = df_profilo_full.copy() if df_profilo_full is not None else pd.DataFrame(columns=COLONNE_PROFILO)
                                _df_upd, _di_u, _pr_u = riallinea_settimane_atleta(
                                    _df_upd, _di_u, _pr_u, _ath_sess, giorni_sett_atleta
                                )
                                salva_csv_sicuro(_df_upd, FILE_DATI)
                                st.success("Serie aggiornata e progressione riallineata!")
                                st.rerun()
                        with _b_del:
                            if st.button(
                                "🗑️ Elimina serie",
                                key=f"ed_btn_del_{_slug_k}_{_n_ser_target}",
                                use_container_width=True,
                            ):
                                _df_upd = df_dati_full.drop(index=_idx_r).copy()
                                _mask_rest = (
                                    (_df_upd["Atleta"].astype(str).str.strip().str.lower() == _ath_sess)
                                    & (_df_upd["Data"].astype(str).str.strip().str.slice(0, 10) == str(data_g)[:10])
                                    & (_df_upd["Sessione"].astype(str).str.strip() == str(sess_g).strip())
                                    & (_df_upd["Esercizio"].astype(str).str.strip() == str(_es_n).strip())
                                )
                                if _mask_rest.any():
                                    _rest_ord = _df_upd.loc[_mask_rest].sort_values(by="N_Serie")
                                    for _pos, _r_idx in enumerate(_rest_ord.index, start=1):
                                        _df_upd_num_cols = ["Peso (kg)", "Ripetizioni", "1RM Stimato (kg)", "Volume (kg)", "Serie", "N_Serie"]
                                        for _c_num in _df_upd_num_cols:
                                            if _c_num in _df_upd.columns:
                                                _df_upd[_c_num] = pd.to_numeric(_df_upd[_c_num].astype("string").str.replace(",", ".", regex=False).str.strip(), errors="coerce")
                                        _coerce_numeric_cols(_df_upd, ['Peso (kg)', 'Ripetizioni', '1RM Stimato (kg)', 'Volume (kg)', 'Serie', 'N_Serie'])
                                        _df_upd.loc[_r_idx, "N_Serie"] = int(_pos)
                                _df_upd = _df_upd.reset_index(drop=True)
                                _di_u = df_diario_full.copy() if df_diario_full is not None else pd.DataFrame(columns=COLONNE_DIARIO)
                                _pr_u = df_profilo_full.copy() if df_profilo_full is not None else pd.DataFrame(columns=COLONNE_PROFILO)
                                _df_upd, _di_u, _pr_u = riallinea_settimane_atleta(
                                    _df_upd, _di_u, _pr_u, _ath_sess, giorni_sett_atleta
                                )
                                salva_csv_sicuro(_df_upd, FILE_DATI)
                                st.success("Serie eliminata e numerazione/settimane riallineate!")
                                st.rerun()


def render_box_macros_atleta(df_m: pd.DataFrame, ath: str):
    r_mac = df_m[df_m["Atleta"] == ath].copy()
    if r_mac.empty:
        st.caption("🥗 Macro non ancora impostati dal coach.")
        return
    if "Tipo Giorno" not in r_mac.columns:
        r_mac["Tipo Giorno"] = "Macros"
    r_mac["Tipo Giorno"] = r_mac["Tipo Giorno"].fillna("Macros").astype(str).str.strip()
    r_mac.loc[r_mac["Tipo Giorno"] == "", "Tipo Giorno"] = "Macros"

    r_on = r_mac[r_mac["Tipo Giorno"].str.lower() == "giorno on"]
    r_off = r_mac[r_mac["Tipo Giorno"].str.lower() == "giorno off"]
    righe = []
    if not r_on.empty or not r_off.empty:
        if not r_on.empty:
            righe.append(("Giorno ON", r_on.iloc[-1]))
        if not r_off.empty:
            righe.append(("Giorno OFF", r_off.iloc[-1]))
    else:
        righe.append(("Macros", r_mac.iloc[-1]))

    out = []
    for lbl_g, u_m in righe:
        note_txt = str(u_m["Note Nutrizionali"]).strip()
        note_html = f" · <em>{note_txt}</em>" if note_txt else ""
        agg_txt = str(u_m["Ultimo Aggiornamento"]).strip() or "—"
        tag_g = (
            f'<span style="background:rgba(225,29,72,0.18);border:1px solid rgba(225,29,72,0.45);border-radius:6px;padding:1px 7px;font-weight:700;font-size:0.78rem;">{lbl_g}</span>'
            if lbl_g != "Macros"
            else ""
        )
        out.append(
            f'<div style="display:flex;flex-wrap:wrap;align-items:center;gap:8px 14px;background:rgba(255,255,255,0.04);border:1px solid rgba(255,255,255,0.12);border-radius:10px;padding:8px 12px;margin:4px 0 6px 0;font-size:0.86rem;">'
            f'{tag_g}'
            f"<span>🥗 <strong>{u_m['Obiettivo']}</strong></span>"
            f"<span>🔥 <strong>{int(u_m['Calorie (kcal)'])}</strong> kcal</span>"
            f"<span>🥩 <strong>{int(u_m['Proteine (g)'])}</strong>g P</span>"
            f"<span>🍚 <strong>{int(u_m['Carboidrati (g)'])}</strong>g C</span>"
            f"<span>🥑 <strong>{int(u_m['Grassi (g)'])}</strong>g G</span>"
            f"<span>💧 <strong>{float(u_m['Acqua (L)']):g}</strong>L</span>"
            f'<span style="opacity:0.72;font-size:0.78rem;">({agg_txt}){note_html}</span>'
            f'</div>'
        )
    st.markdown("".join(out), unsafe_allow_html=True)


def render_cronometro():
    if "timer_durata" not in st.session_state:
        st.session_state.timer_durata = 90
    if "timer_running" not in st.session_state:
        st.session_state.timer_running = False
    if "timer_end_ts" not in st.session_state:
        st.session_state.timer_end_ts = 0.0
    if "timer_residui" not in st.session_state:
        st.session_state.timer_residui = 90
    if "timer_paused" not in st.session_state:
        st.session_state.timer_paused = False
    if "timer_open" not in st.session_state:
        st.session_state.timer_open = False
    if "timer_alarm_nonce" not in st.session_state:
        st.session_state.timer_alarm_nonce = 0

    if st.session_state.timer_running:
        rimanenti_top = max(0, int(round(st.session_state.timer_end_ts - time.time())))
        if rimanenti_top <= 0:
            st.session_state.timer_running = False
            st.session_state.timer_residui = 0
            st.session_state.timer_open = True
            st.session_state.timer_alarm_nonce += 1
        else:
            st.session_state.timer_residui = rimanenti_top

    stato_etichetta = ""
    if st.session_state.timer_running:
        stato_etichetta = f" · In corso ({int(st.session_state.timer_residui)}s)"
    elif st.session_state.timer_paused:
        stato_etichetta = f" · In pausa ({int(st.session_state.timer_residui)}s)"

    is_expanded = bool(
        st.session_state.timer_open
        or st.session_state.timer_running
        or st.session_state.timer_paused
    )

    with st.expander(
        f"⏱️ Cronometro Recupero Serie{stato_etichetta}",
        expanded=is_expanded,
    ):

        preset_cols = st.columns(4)
        presets = [("60s", 60), ("90s", 90), ("120s", 120), ("180s", 180)]
        for idx, (lbl_p, sec_p) in enumerate(presets):
            with preset_cols[idx]:
                if st.button(lbl_p, use_container_width=True, key=f"btn_timer_preset_{sec_p}"):
                    st.session_state.timer_running = False
                    st.session_state.timer_paused = False
                    st.session_state.timer_durata = sec_p
                    st.session_state.timer_residui = sec_p
                    st.session_state.timer_open = True
                    st.session_state.timer_alarm_nonce += 1
                    st.rerun()

        val_input = (
            int(st.session_state.timer_residui)
            if not st.session_state.timer_running
            else max(1, int(st.session_state.timer_durata))
        )
        custom_sec = st.number_input(
            "Secondi recupero",
            min_value=5,
            max_value=900,
            value=max(5, val_input),
            step=5,
            key="input_timer_sec",
        )

        if st.session_state.timer_running:
            rimanenti = max(0, int(round(st.session_state.timer_end_ts - time.time())))
            if rimanenti <= 0:
                st.session_state.timer_running = False
                st.session_state.timer_residui = 0
                st.session_state.timer_open = True
                st.session_state.timer_alarm_nonce += 1
            else:
                st.session_state.timer_residui = rimanenti
        else:
            rimanenti = int(st.session_state.timer_residui)

        c1, c2, c3, c4 = st.columns(4)
        with c1:
            if not st.session_state.timer_running:
                if st.button("▶️ Avvia", use_container_width=True, key="btn_timer_start"):
                    base_sec = (
                        int(st.session_state.timer_residui)
                        if (st.session_state.timer_paused and int(st.session_state.timer_residui) > 0)
                        else int(custom_sec)
                    )
                    st.session_state.timer_durata = int(custom_sec)
                    st.session_state.timer_residui = base_sec
                    st.session_state.timer_end_ts = time.time() + base_sec
                    st.session_state.timer_running = True
                    st.session_state.timer_paused = False
                    st.session_state.timer_open = True
                    st.session_state.timer_alarm_nonce += 1
                    st.rerun()
            else:
                if st.button("⏸️ Pausa", use_container_width=True, key="btn_timer_pause"):
                    st.session_state.timer_residui = max(
                        0, int(round(st.session_state.timer_end_ts - time.time()))
                    )
                    st.session_state.timer_running = False
                    st.session_state.timer_paused = True
                    st.session_state.timer_open = True
                    st.rerun()
        with c2:
            if st.button("🔄 Reset", use_container_width=True, key="btn_timer_reset"):
                st.session_state.timer_running = False
                st.session_state.timer_paused = False
                st.session_state.timer_residui = int(custom_sec)
                st.session_state.timer_durata = int(custom_sec)
                st.session_state.timer_open = True
                st.session_state.timer_alarm_nonce += 1
                st.rerun()
        with c3:
            if st.button("🔔 Test Suono", use_container_width=True, key="btn_timer_test_beep"):
                st.session_state.timer_open = True
                st.session_state.timer_alarm_nonce += 1
        with c4:
            if st.button("🔇 Stop", use_container_width=True, key="btn_timer_stop_alarm"):
                st.session_state.timer_open = True
                st.session_state.timer_alarm_nonce += 1

        end_ms = int(st.session_state.timer_end_ts * 1000)
        rem_init = max(0, int(rimanenti))
        running_js = "true" if st.session_state.timer_running else "false"
        paused_js = "true" if st.session_state.timer_paused else "false"
        nonce_val = int(st.session_state.timer_alarm_nonce)

        html_timer = f"""
        <div style="background:#111827;border:1px solid #374151;border-radius:12px;padding:12px 14px;text-align:center;margin-top:6px;">
            <div id="rp-timer-display" style="font-family:monospace;font-size:2.1rem;font-weight:800;color:#fb7185;line-height:1.15;">00:00</div>
            <div id="rp-timer-status" style="font-size:0.9rem;color:#e5e7eb;margin-top:4px;">Pronto</div>
            <div id="rp-alarm-banner" style="display:none;margin-top:10px;padding:10px;border-radius:10px;background:#7f1d1d;border:1px solid #ef4444;color:#fef2f2;">
                <div style="font-weight:700;margin-bottom:8px;">🔔 Recupero completato! Avviso attivo</div>
                <button id="rp-btn-mute-alarm" type="button" style="background:#ef4444;color:#ffffff;border:none;border-radius:8px;padding:8px 16px;font-weight:700;cursor:pointer;font-size:0.92rem;">
                    🔇 Disattiva allarme
                </button>
            </div>
        </div>
        <script>
        (function() {{
            const endMs = {end_ms};
            let remSec = {rem_init};
            const isRunning = {running_js};
            const isPaused = {paused_js};
            const alarmNonce = {nonce_val};

            const displayEl = document.getElementById("rp-timer-display");
            const statusEl = document.getElementById("rp-timer-status");
            const bannerEl = document.getElementById("rp-alarm-banner");
            const muteBtn = document.getElementById("rp-btn-mute-alarm");

            let alarmLoopId = null;
            let alarmActive = false;
            let audioCtx = null;

            function fmt(sec) {{
                const s = Math.max(0, Math.floor(sec));
                const m = Math.floor(s / 60);
                const r = s % 60;
                return String(m).padStart(2, "0") + ":" + String(r).padStart(2, "0");
            }}

            function playLoudBurst() {{
                try {{
                    const AudioCtx = window.AudioContext || window.webkitAudioContext;
                    if (!AudioCtx) return;
                    if (!audioCtx) {{
                        audioCtx = new AudioCtx();
                    }}
                    if (audioCtx.state === "suspended") {{
                        audioCtx.resume();
                    }}
                    const now = audioCtx.currentTime;
                    const notes = [
                        {{ freq: 987.77, start: 0.00, dur: 0.16 }},
                        {{ freq: 1318.51, start: 0.18, dur: 0.22 }},
                        {{ freq: 987.77, start: 0.44, dur: 0.16 }},
                        {{ freq: 1318.51, start: 0.62, dur: 0.26 }},
                    ];
                    notes.forEach(n => {{
                        const osc = audioCtx.createOscillator();
                        const gain = audioCtx.createGain();
                        osc.type = "square";
                        osc.frequency.setValueAtTime(n.freq, now + n.start);
                        gain.gain.setValueAtTime(0.001, now + n.start);
                        gain.gain.linearRampToValueAtTime(0.95, now + n.start + 0.015);
                        gain.gain.exponentialRampToValueAtTime(0.01, now + n.start + n.dur);
                        osc.connect(gain);
                        gain.connect(audioCtx.destination);
                        osc.start(now + n.start);
                        osc.stop(now + n.start + n.dur + 0.02);
                    }});
                }} catch (e) {{}}
            }}

            function stopAlarm() {{
                alarmActive = false;
                if (alarmLoopId !== null) {{
                    clearInterval(alarmLoopId);
                    alarmLoopId = null;
                }}
                if (bannerEl) {{
                    bannerEl.style.display = "none";
                }}
            }}

            function startPersistentAlarm() {{
                if (alarmActive) return;
                alarmActive = true;
                if (bannerEl) {{
                    bannerEl.style.display = "block";
                }}
                playLoudBurst();
                alarmLoopId = setInterval(() => {{
                    if (alarmActive) {{
                        playLoudBurst();
                    }}
                }}, 1800);
            }}

            if (muteBtn) {{
                muteBtn.addEventListener("click", function() {{
                    stopAlarm();
                    if (statusEl && !isRunning && !isPaused) {{
                        statusEl.textContent = "Allarme disattivato";
                    }}
                }});
            }}

            stopAlarm();

            function tick() {{
                let cur = remSec;
                if (isRunning) {{
                    cur = Math.max(0, Math.round((endMs - Date.now()) / 1000));
                }}
                if (displayEl) {{
                    displayEl.textContent = fmt(cur);
                }}
                if (isRunning) {{
                    if (statusEl) statusEl.textContent = "Recupero in corso...";
                    if (cur <= 0) {{
                        if (statusEl) statusEl.textContent = "Tempo scaduto!";
                        startPersistentAlarm();
                    }}
                }} else if (isPaused) {{
                    if (statusEl) statusEl.textContent = "In pausa";
                }} else {{
                    if (statusEl && !alarmActive) {{
                        statusEl.textContent = cur === 0 ? "Tempo scaduto — premi Disattiva allarme o Reset" : "Pronto";
                    }}
                }}
            }}

            tick();
            const timerInt = setInterval(tick, 250);
            window.addEventListener("beforeunload", function() {{
                clearInterval(timerInt);
                stopAlarm();
            }}, {{ once: true }});
        }})();
        </script>
        """
        components.html(html_timer, height=165)

def carica_chat() -> pd.DataFrame:
    _ck = f"__df_norm_{FILE_CHAT}"
    if _ck in st.session_state:
        return st.session_state[_ck].copy()
    _gs = leggi_tabella(FILE_CHAT)
    if _gs is not None and not _gs.empty:
        df = _gs.fillna("")
    elif os.path.exists(FILE_CHAT):
        df = carica_csv_veloce(FILE_CHAT, dtype_str=True)
    else:
        df = pd.DataFrame(columns=COLONNE_CHAT)
    for col in COLONNE_CHAT:
        if col not in df.columns:
            df[col] = ""
    df["Atleta"] = df["Atleta"].astype(str).str.strip().str.lower()
    df["Mittente"] = df["Mittente"].astype(str).str.strip()
    df["Ruolo"] = df["Ruolo"].astype(str).str.strip().str.lower()
    df["Messaggio"] = df["Messaggio"].astype(str)
    df["Timestamp"] = df["Timestamp"].astype(str)
    res = df[COLONNE_CHAT]
    st.session_state[f"__df_norm_{FILE_CHAT}"] = res
    return res.copy()


def render_thread_chat(df_c: pd.DataFrame, atleta: str, chiave_prefisso: str, consenti_elimina: bool = False):
    sub_c = df_c[df_c["Atleta"] == str(atleta).strip().lower()].copy()
    if sub_c.empty:
        st.info("Nessun messaggio ancora in questa chat privata. Scrivi il primo messaggio qui sotto!")
        return df_c

    for idx_m, r_m in sub_c.iterrows():
        is_coach = str(r_m["Ruolo"]).strip().lower() == "coach"
        autore_lbl = f"🐺 Coach ({r_m['Mittente'] or 'coach'})" if is_coach else f"🏋️ {str(r_m['Atleta']).capitalize()}"
        ts_lbl = str(r_m["Timestamp"])
        msg_txt = str(r_m["Messaggio"])
        bordo_col = "#e11d48" if is_coach else "#38bdf8"

        if consenti_elimina:
            c_msg, c_del = st.columns([6.5, 1])
            with c_msg:
                st.markdown(
                    f"""
                    <div class="rp-card-soft" style="border-left:3px solid {bordo_col};padding:10px 14px;margin:6px 0;">
                        <strong>{autore_lbl}</strong> · <small style="opacity:0.7;">{ts_lbl}</small>
                        <p style="margin:6px 0 0 0;white-space:pre-wrap;">{msg_txt}</p>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            with c_del:
                if st.button("🗑️", key=f"{chiave_prefisso}_del_{idx_m}", help="Elimina messaggio"):
                    df_c = df_c.drop(idx_m).reset_index(drop=True)
                    salva_csv_sicuro(df_c, FILE_CHAT)
                    st.rerun()
        else:
            st.markdown(
                f"""
                <div class="rp-card-soft" style="border-left:3px solid {bordo_col};padding:10px 14px;margin:6px 0;">
                    <strong>{autore_lbl}</strong> · <small style="opacity:0.7;">{ts_lbl}</small>
                    <p style="margin:6px 0 0 0;white-space:pre-wrap;">{msg_txt}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )
    return df_c


def render_box_vitastrong():
    st.markdown(
        f"""
        <div class="rp-promo">
            <strong>💪 Partner Vitastrong — Codice Sconto {VITASTRONG_DISCOUNT}</strong><br/>
            <small>Usa il codice <code>{VITASTRONG_CODE}</code> sul sito Vitastrong per ottenere il <strong>{VITASTRONG_DISCOUNT} di sconto</strong>.</small>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.code(VITASTRONG_CODE, language=None)


def carica_utenti() -> pd.DataFrame:
    try:
        _f = globals().get("FILE_UTENTI", "utenti.csv")
        if "gsheets_attivo" in globals() and gsheets_attivo():
            _df = leggi_tabella(_f)
            if _df is not None and not _df.empty:
                return _df
        if Path(_f).exists():
            return carica_csv_veloce(_f, dtype_str=True)
    except Exception:
        pass
    return pd.DataFrame()

def carica_diario() -> pd.DataFrame:
    try:
        _f = globals().get("FILE_DIARIO", "diario.csv")
        if "gsheets_attivo" in globals() and gsheets_attivo():
            _df = leggi_tabella(_f)
            if _df is not None and not _df.empty:
                return _df
        if Path(_f).exists():
            return carica_csv_veloce(_f, dtype_str=True)
    except Exception:
        pass
    _cols = globals().get("COLONNE_DIARIO", [])
    return pd.DataFrame(columns=_cols) if _cols else pd.DataFrame()

def carica_profilo() -> pd.DataFrame:
    try:
        _f = globals().get("FILE_PROFILO", "profilo.csv")
        if "gsheets_attivo" in globals() and gsheets_attivo():
            _df = leggi_tabella(_f)
            if _df is not None and not _df.empty:
                return _df
        if Path(_f).exists():
            return carica_csv_veloce(_f, dtype_str=False)
    except Exception:
        pass
    _cols = globals().get("COLONNE_PROFILO", [])
    return pd.DataFrame(columns=_cols) if _cols else pd.DataFrame()

def carica_scheda() -> pd.DataFrame:
    try:
        _f = globals().get("FILE_SCHEDA", "scheda.csv")
        _df_csv = carica_csv_veloce(_f, dtype_str=True) if Path(_f).exists() else pd.DataFrame()
        if "gsheets_attivo" in globals() and gsheets_attivo():
            _df = leggi_tabella(_f)
            if _df is not None and not _df.empty:
                if not _df_csv.empty and "Atleta" in _df.columns and "Atleta" in _df_csv.columns:
                    _ath_gs = set(_df["Atleta"].astype(str).str.strip().str.lower())
                    _missing_rows = _df_csv[~_df_csv["Atleta"].astype(str).str.strip().str.lower().isin(_ath_gs)].copy()
                    if not _missing_rows.empty:
                        _df = pd.concat([_df, _missing_rows], ignore_index=True)
                        try:
                            salva_csv_sicuro(_df, _f)
                        except Exception:
                            pass
                return _df
        if not _df_csv.empty:
            return _df_csv
    except Exception:
        pass
    _cols = globals().get("COLONNE_SCHEDA", [])
    return pd.DataFrame(columns=_cols) if _cols else pd.DataFrame()

def carica_macros() -> pd.DataFrame:
    try:
        _f = globals().get("FILE_MACROS", "macros.csv")
        if "gsheets_attivo" in globals() and gsheets_attivo():
            _df = leggi_tabella(_f)
            if _df is not None and not _df.empty:
                return _df
        if Path(_f).exists():
            return carica_csv_veloce(_f, dtype_str=False)
    except Exception:
        pass
    _cols = globals().get("COLONNE_MACROS", [])
    return pd.DataFrame(columns=_cols) if _cols else pd.DataFrame()

df_utenti = carica_utenti()
def carica_dati_carichi() -> pd.DataFrame:
    try:
        _f = globals().get("FILE_DATI", "dati_carichi.csv")
        if "gsheets_attivo" in globals() and gsheets_attivo():
            _df = leggi_tabella(_f)
            if _df is not None and not _df.empty:
                return _df
        if Path(_f).exists():
            return carica_csv_veloce(_f, dtype_str=False)
    except Exception:
        pass
    _cols = globals().get("COLONNE_DATI", [])
    return pd.DataFrame(columns=_cols) if _cols else pd.DataFrame()

df_dati = carica_dati_carichi()
df_diario = carica_diario()
df_profilo = carica_profilo()
df_scheda = carica_scheda()
df_macros = carica_macros()
df_chat = carica_chat()

if not df_dati.empty:
    for ath in [a for a in df_dati["Atleta"].unique().tolist() if a]:
        row_u = df_utenti[df_utenti["Username"] == ath]
        g_ath = int(row_u.iloc[0]["GiorniSettimana"]) if not row_u.empty else 4
        df_dati, df_diario, df_profilo = riallinea_settimane_atleta(
            df_dati, df_diario, df_profilo, ath, g_ath
        )

if "utente_loggato" not in st.session_state:
    st.session_state.utente_loggato = None
if "login_tentativi" not in st.session_state:
    st.session_state.login_tentativi = 0
if "login_blocco_fino" not in st.session_state:
    st.session_state.login_blocco_fino = 0.0

if st.session_state.utente_loggato is None:
    qp_user = str(st.query_params.get("rp_u", "")).strip().lower()
    qp_token = str(st.query_params.get("rp_t", "")).strip()
    if qp_user and qp_token:
        if isinstance(df_utenti, pd.DataFrame) and not df_utenti.empty:
            if verifica_auth_token(qp_user, qp_token, df_utenti):
                st.session_state.utente_loggato = qp_user
            else:
                pulisci_sessione_persistente()

st.markdown(
    f"""
    <div class="rp-hero">
        {logo_html}
        <div>
            <span class="rp-hero-badge">RP Coaching System · Codice Vitastrong: {VITASTRONG_CODE} ({VITASTRONG_DISCOUNT})</span>
            <p class="rp-hero-title">RP Coaching — Performance & Coaching</p>
            <p class="rp-hero-sub" style="margin-top:6px;color:#f3f4f6;font-weight:500;">Benvenuto in RP Coaching: costanza, metodo e dati concreti trasformano ogni singolo allenamento in risultati reali.</p>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# --- SCHERMATA DI ACCESSO / REGISTRAZIONE ---
if st.session_state.utente_loggato is None:
    tab_login, tab_reg = st.tabs(["🔐 Accedi", "✨ Registrati (In Approvazione)"])

    with tab_login:
        ora_attuale = time.time()
        if ora_attuale < st.session_state.login_blocco_fino:
            sec_rimasti = int(st.session_state.login_blocco_fino - ora_attuale)
            st.error(f"Troppi tentativi errati. Riprova tra {sec_rimasti} secondi.")
        else:
            with st.form("form_login"):
                st.subheader("Accedi alla tua area")
                user_in = st.text_input("Nome Utente").strip().lower()
                pin_in = st.text_input("PIN / Password", type="password")
                if st.form_submit_button("Entra", use_container_width=True):
                    utente = df_utenti[df_utenti["Username"] == user_in]
                    if utente.empty or not verifica_pin(
                        pin_in, str(utente.iloc[0]["PinHash"])
                    ):
                        st.session_state.login_tentativi += 1
                        if st.session_state.login_tentativi >= 5:
                            st.session_state.login_blocco_fino = time.time() + 180
                            st.session_state.login_tentativi = 0
                            st.error(
                                "Troppi tentativi errati: accesso temporaneamente bloccato per 3 minuti."
                            )
                        else:
                            st.error("Nome utente o PIN errati.")
                    else:
                        stato_ut = str(utente.iloc[0]["Stato"]).strip().lower()
                        scad_ut = str(utente.iloc[0]["Scadenza"]).strip()
                        if user_in not in COACH_USERS and stato_ut == "in attesa":
                            st.warning(
                                "Registrazione ricevuta: il tuo account è in attesa di approvazione manuale da parte del coach."
                            )
                        elif user_in not in COACH_USERS and (
                            stato_ut != "attivo" or scadenza_superata(scad_ut)
                        ):
                            st.error(
                                "Account sospeso o abbonamento scaduto. Contatta il coach per attivare o rinnovare l'accesso."
                            )
                        else:
                            if not str(utente.iloc[0]["PinHash"]).startswith("pbkdf2$"):
                                df_utenti.loc[
                                    df_utenti["Username"] == user_in, "PinHash"
                                ] = hash_pin_sicuro(pin_in)
                                salva_csv_sicuro(df_utenti, FILE_UTENTI)
                            st.session_state.login_tentativi = 0
                            for _k_tmp in ("rec_user_in", "rec_email_in", "rec_new_pin", "rec_conf_pin"):
                                st.session_state.pop(_k_tmp, None)
                            imposta_sessione_persistente(user_in, df_utenti)
                            st.rerun()

        with st.expander("🔑 Password dimenticata? Recupera account"):
            st.caption(
                "Inserisci il tuo Username e l'Email associata al tuo account per impostare una nuova password."
            )
            rec_user = st.text_input("Username", key="rec_user_in").strip()
            rec_email = st.text_input("Email associata all'account", key="rec_email_in").strip().lower()
            rec_new_pin = st.text_input("Nuova password / PIN (minimo 6 caratteri)", type="password", key="rec_new_pin").strip()
            rec_conf_pin = st.text_input("Conferma nuova password / PIN", type="password", key="rec_conf_pin").strip()

            if st.button("Reimposta password", key="btn_reset_pwd_atleta"):
                if not rec_user or not rec_email:
                    st.error("Inserisci sia Username che Email.")
                elif len(rec_new_pin) < 6:
                    st.error("La nuova password / PIN deve avere almeno 6 caratteri.")
                elif rec_new_pin != rec_conf_pin:
                    st.error("Le due password non coincidono.")
                else:
                    if "Email" not in df_utenti.columns:
                        df_utenti["Email"] = ""
                    mask_rec = (
                        df_utenti["Username"].astype(str).str.strip().str.lower() == rec_user.lower()
                    ) & (
                        df_utenti["Email"].fillna("").astype(str).str.strip().str.lower() == rec_email
                    )
                    if not mask_rec.any():
                        st.error(
                            "Nessun account trovato con questa combinazione di Username ed Email. "
                            "Se non avevi ancora associato l'email, chiedi al coach di aggiungerla."
                        )
                    else:
                        df_utenti.loc[mask_rec, "PinHash"] = hash_pin_sicuro(rec_new_pin)
                        salva_csv_sicuro(df_utenti, FILE_UTENTI)
                        st.session_state.login_tentativi = 0
                        st.session_state.login_blocco_fino = 0.0
                        st.success("Password reimpostata! Ora puoi accedere con la nuova password.")

    with tab_reg:
        with st.form("form_reg"):
            st.subheader("Registrati per il coaching")
            st.caption(
                "Puoi registrare il tuo account qui, ma l'accesso sarà attivo solo dopo che il coach avrà approvato manualmente il tuo profilo."
            )
            new_user = st.text_input("Scegli un Nome Utente").strip().lower()
            giorni_reg = st.selectbox(
                "Quanti giorni ti alleni a settimana?", [1, 2, 3, 4, 5, 6, 7], index=3
            )
            new_pin = st.text_input(
                "Scegli un PIN / Password (minimo 6 caratteri)", type="password"
            )
            conf_pin = st.text_input("Conferma PIN / Password", type="password")
            email_reg = st.text_input("Email (consigliata per recupero password)", placeholder="nome@esempio.com").strip()
            consenso_privacy = st.checkbox(
                "Acconsento al trattamento dei miei dati di allenamento e benessere (peso, altezza, digestione) per finalità di coaching."
            )

            if st.form_submit_button("Invia richiesta di iscrizione", use_container_width=True):
                if not new_user or not new_pin:
                    st.warning("Compila tutti i campi.")
                elif len(new_pin) < 6:
                    st.warning("Inserisci almeno 6 caratteri per il PIN / Password.")
                elif new_pin != conf_pin:
                    st.error("I due PIN non coincidono.")
                elif not consenso_privacy:
                    st.warning("Devi accettare il consenso per inviare la richiesta.")
                elif new_user in df_utenti["Username"].values:
                    st.error("Questo nome utente è già occupato.")
                elif new_user in COACH_USERS and not df_utenti[
                    df_utenti["Username"].isin(COACH_USERS)
                ].empty:
                    st.error("Questo nome utente è riservato al coach.")
                else:
                    stato_iniziale = (
                        "Attivo" if new_user in COACH_USERS else "In attesa"
                    )
                    nuovo_ut = pd.DataFrame(
                        [
                            [
                                new_user,
                                hash_pin_sicuro(new_pin),
                                stato_iniziale,
                                "",
                                str(giorni_reg),
                                email_reg,
                            ]
                        ],
                        columns=COLONNE_UTENTI,
                    )
                    df_utenti = pd.concat([df_utenti, nuovo_ut], ignore_index=True)
                    salva_csv_sicuro(df_utenti, FILE_UTENTI)
                    if stato_iniziale == "Attivo":
                        st.success("Account Coach creato! Ora puoi accedere.")
                    else:
                        st.success(
                            "Richiesta inviata! Il tuo account è in stato 'In attesa' finché il coach non lo approva dalla Lavagna Coach."
                        )

    render_box_vitastrong()

# --- LAVAGNA DEL COACH (ADMIN - SENZA CRONOMETRO) ---
elif st.session_state.utente_loggato in COACH_USERS:

    # --- RICHIESTE DI ACCESSO PRIORITARIE IN CIMA ALLA LAVAGNA COACH ---
    _in_attesa_top = df_utenti[
        (~df_utenti["Username"].isin(COACH_USERS))
        & (df_utenti["Stato"].astype(str).str.strip().str.lower() == "in attesa")
    ]
    if not _in_attesa_top.empty:
        with st.container(border=True):
            st.markdown(f"### 🚨 Richieste di accesso in attesa ({len(_in_attesa_top)})")
            st.caption("Approvazione rapida in cima alla lavagna senza dover scorrere le schede.")
            for _, _r_att in _in_attesa_top.iterrows():
                _u_att = _r_att["Username"]
                _email_att = str(_r_att["Email"]).strip() if "Email" in _r_att and pd.notna(_r_att["Email"]) else ""
                _c1, _c2, _c3 = st.columns([3.2, 1.2, 1.2])
                with _c1:
                    _info_extra = f" · `{_email_att}`" if _email_att else ""
                    st.markdown(f"**{_u_att}** · {_r_att['GiorniSettimana']} giorni/sett{_info_extra}")
                with _c2:
                    if st.button("✅ Approva", key=f"top_app_{_u_att}", use_container_width=True):
                        df_utenti.loc[df_utenti["Username"] == _u_att, "Stato"] = "Attivo"
                        salva_csv_sicuro(df_utenti, FILE_UTENTI)
                        st.success(f"Atleta '{_u_att}' approvato e attivato!")
                        st.rerun()
                with _c3:
                    if st.button("❌ Rifiuta", key=f"top_rif_{_u_att}", use_container_width=True):
                        df_utenti = df_utenti[df_utenti["Username"] != _u_att].reset_index(drop=True)
                        salva_csv_sicuro(df_utenti, FILE_UTENTI)
                        st.success(f"Richiesta di '{_u_att}' rifiutata.")
                        st.rerun()

    col_titolo, col_out = st.columns([5, 1])
    with col_titolo:
        st.subheader("📋 Lavagna Coach — Controllo & Gestione Atleti")
    _atleti_lista_scad = sorted([u for u in df_utenti["Username"].dropna().astype(str).unique() if u.lower() != "coach"])
    if _atleti_lista_scad:
        with st.expander("💳 Gestione Scadenza Abbonamenti & Note Atleti", expanded=False):
            _ath_sc_sel = st.selectbox("Seleziona atleta", _atleti_lista_scad, key="coach_scad_ath_sel")
            _mask_u_sc = df_utenti["Username"] == _ath_sc_sel
            _sc_att_raw = str(df_utenti.loc[_mask_u_sc, "ScadenzaAbbonamento"].iloc[0] if _mask_u_sc.any() else "").strip()[:10]
            _nt_att_raw = str(df_utenti.loc[_mask_u_sc, "NotaScadenza"].iloc[0] if _mask_u_sc.any() else "").strip()
            try:
                _dt_init = datetime.date.fromisoformat(_sc_att_raw) if _sc_att_raw else datetime.date.today()
            except Exception:
                _dt_init = datetime.date.today()
            _c1, _c2, _c3 = st.columns([2, 3, 1])
            with _c1:
                _has_sc = st.checkbox("Imposta data scadenza", value=bool(_sc_att_raw), key=f"chk_sc_{_ath_sc_sel}")
                _dt_new = st.date_input("Data scadenza", value=_dt_init, key=f"dt_sc_{_ath_sc_sel}")
            with _c2:
                _nt_new = st.text_input("Nota abbonamento (in piccolo)", value=_nt_att_raw, placeholder="Es. Rinnovo mensile / Pagato bonifico", key=f"nt_sc_{_ath_sc_sel}")
            with _c3:
                st.write("")
                st.write("")
                if st.button("Salva", key=f"btn_save_sc_{_ath_sc_sel}"):
                    df_utenti.loc[_mask_u_sc, "ScadenzaAbbonamento"] = _dt_new.isoformat() if _has_sc else ""
                    df_utenti.loc[_mask_u_sc, "NotaScadenza"] = _nt_new.strip()
                    salva_csv_sicuro(df_utenti, FILE_UTENTI)
                    st.success(f"Salvata scadenza per {_ath_sc_sel}.")
                    st.rerun()
            for _u_item in _atleti_lista_scad:
                _row_u_i = df_utenti[df_utenti["Username"] == _u_item].iloc[0]
                _barra_scadenza_abbonamento(
                    _row_u_i.get("ScadenzaAbbonamento", ""),
                    _row_u_i.get("NotaScadenza", ""),
                    per_coach=True,
                    atleta_nome=_u_item,
                )
    with col_out:
        if st.button("Esci", use_container_width=True):
            pulisci_sessione_persistente()
            st.rerun()

    tutti_atleti_coach = sorted(
        df_utenti[~df_utenti["Username"].isin(COACH_USERS)]["Username"].unique().tolist()
    )
    if not df_dati.empty:
        tutti_atleti_coach = sorted(
            set(tutti_atleti_coach)
            | set([a for a in df_dati["Atleta"].unique().tolist() if a])
        )

    if not df_dati.empty:
        m1, m2, m3, m4 = st.columns(4)
        with m1:
            st.metric("Atleti con dati", df_dati["Atleta"].nunique())
        with m2:
            st.metric("Giorni totali svolti", df_dati["Data"].nunique())
        with m3:
            st.metric("Serie registrate", len(df_dati))
        with m4:
            st.metric("Esercizi", df_dati["Esercizio"].nunique())

        st.divider()
        if "coach_filtro_atleta_v2" not in st.session_state:
            st.session_state["coach_filtro_atleta_v2"] = "Tutti gli atleti"
        lista_atleti = ["Tutti gli atleti"] + sorted(
            [a for a in tutti_atleti_coach if a]
        )
        if st.session_state["coach_filtro_atleta_v2"] not in lista_atleti:
            st.session_state["coach_filtro_atleta_v2"] = "Tutti gli atleti"

        f1, f2, f3, f4 = st.columns(4)
        with f1:
            filtro_atleta = st.selectbox(
                "Atleta",
                lista_atleti,
                key="coach_filtro_atleta_v2",
            )
        _df_pool_filtri = (
            df_dati[df_dati["Atleta"] == filtro_atleta]
            if filtro_atleta != "Tutti gli atleti"
            else df_dati
        )
        with f2:
            lista_sett = ["Tutte le settimane"] + sorted(
                [s for s in _df_pool_filtri["Settimana"].dropna().astype(str).unique().tolist() if s]
            )
            if st.session_state.get("coach_filtro_sett_v2") not in lista_sett:
                st.session_state["coach_filtro_sett_v2"] = "Tutte le settimane"
            filtro_sett = st.selectbox(
                "Settimana", lista_sett, key="coach_filtro_sett_v2"
            )
        with f3:
            lista_sess = ["Tutte le sessioni"] + sorted(
                [s for s in _df_pool_filtri["Sessione"].dropna().astype(str).unique().tolist() if s]
            )
            if st.session_state.get("coach_filtro_sess_v2") not in lista_sess:
                st.session_state["coach_filtro_sess_v2"] = "Tutte le sessioni"
            filtro_sess = st.selectbox(
                "Sessione", lista_sess, key="coach_filtro_sess_v2"
            )
        with f4:
            lista_es = ["Tutti gli esercizi"] + sorted(
                [e for e in _df_pool_filtri["Esercizio"].dropna().astype(str).unique().tolist() if e]
            )
            if st.session_state.get("coach_filtro_es_v2") not in lista_es:
                st.session_state["coach_filtro_es_v2"] = "Tutti gli esercizi"
            filtro_es = st.selectbox(
                "Esercizio", lista_es, key="coach_filtro_es_v2"
            )

        df_coach = df_dati.copy()
        if filtro_atleta != "Tutti gli atleti":
            df_coach = df_coach[df_coach["Atleta"] == filtro_atleta]
        if filtro_sett != "Tutte le settimane":
            df_coach = df_coach[df_coach["Settimana"] == filtro_sett]
        if filtro_sess != "Tutte le sessioni":
            df_coach = df_coach[df_coach["Sessione"] == filtro_sess]
        if filtro_es != "Tutti gli esercizi":
            df_coach = df_coach[df_coach["Esercizio"] == filtro_es]

        vista_coach = st.radio(
            "Modalità lettura allenamenti",
            ["📖 Schede leggibili per sessione", "📊 Tabella completa grezza"],
            horizontal=True,
        )

        st.divider()
        with st.expander("🗂️ Scheda Unica Atleta", expanded=True):
            _esclusi_u = {"coach", "coachrp", "admin", "staff", "__coach_profilo__", ""}
            _mappa_atleti_u = {}
            for _df_nome in ("df_utenti", "df_profilo", "df_scheda", "df_dati", "df_diario", "df_macros"):
                if _df_nome in locals():
                    _df_tmp_u = locals()[_df_nome]
                    if hasattr(_df_tmp_u, "empty") and not _df_tmp_u.empty:
                        for _col_u in ("Username", "Utente", "Atleta", "Nome"):
                            if _col_u in _df_tmp_u.columns:
                                for _val_u in _df_tmp_u[_col_u].dropna().tolist():
                                    _s_u = str(_val_u).strip()
                                    _k_u = _s_u.lower()
                                    if _k_u and _k_u not in _esclusi_u and not _k_u.startswith("coach"):
                                        _mappa_atleti_u.setdefault(_k_u, _s_u)
            _lista_atleti_u = [_mappa_atleti_u[k] for k in sorted(_mappa_atleti_u.keys(), key=lambda x: _mappa_atleti_u[x].lower())]
            if not _lista_atleti_u:
                st.info("Nessun atleta disponibile al momento.")
            else:
                _ath_sel_u = st.selectbox("Seleziona atleta", _lista_atleti_u, key="coach_scheda_unica_sel")
                _ath_sel_norm = str(_ath_sel_u).strip().lower()
                c_top_l, c_top_r = st.columns([1, 3])
                with c_top_l:
                    _av_shown = False
                    if "df_utenti" in locals() and not df_utenti.empty:
                        _id_col = "Username" if "Username" in df_utenti.columns else ("Utente" if "Utente" in df_utenti.columns else None)
                        _av_col = "Avatar" if "Avatar" in df_utenti.columns else ("avatar" if "avatar" in df_utenti.columns else None)
                        if _id_col and _av_col:
                            _r_av = df_utenti[df_utenti[_id_col].astype(str).str.strip().str.lower() == _ath_sel_norm]
                            if not _r_av.empty:
                                _raw_av = str(_r_av.iloc[0][_av_col] or "").strip()
                                if _raw_av:
                                    st.markdown(f'<img src="{_normalizza_avatar_src(_raw_av)}" style="width:120px;height:120px;border-radius:12px;object-fit:cover;" />', unsafe_allow_html=True)
                                    _av_shown = True
                    if not _av_shown:
                        for _ext in ("png", "jpg", "jpeg", "webp"):
                            for _cand in (Path(f"avatar_{_ath_sel_norm}.{_ext}"), Path("avatars") / f"{_ath_sel_norm}.{_ext}"):
                                if _cand.exists():
                                    st.image(str(_cand), caption=_ath_sel_u, width="stretch")
                                    _av_shown = True
                                    break
                            if _av_shown:
                                break
                    if not _av_shown:
                        st.caption("Nessuna foto profilo salvata")
                with c_top_r:
                    st.markdown(f"#### Atleta: `{_ath_sel_u}`")
                    if "df_utenti" in locals() and not df_utenti.empty and "Utente" in df_utenti.columns:
                        _u_row = df_utenti[df_utenti["Utente"].astype(str).str.strip().str.lower() == _ath_sel_norm]
                        if not _u_row.empty:
                            st.dataframe(_u_row, width="stretch", hide_index=True)
                t_u_mis, t_u_sch, t_u_car, t_u_mac, t_u_fil = st.tabs(["📏 Misure & Correzione", "📋 Scheda", "🏋️ Carichi & Sessioni", "🥗 Macros", "📁 File"])
                with t_u_mis:
                    _p_ath_u = df_profilo[df_profilo["Atleta"].astype(str).str.strip().str.lower() == _ath_sel_norm] if not df_profilo.empty else pd.DataFrame(columns=COLONNE_PROFILO)
                    if _p_ath_u.empty:
                        st.caption("Nessuna misura registrata per questo atleta.")
                    else:
                        st.dataframe(_p_ath_u.tail(10), width="stretch", hide_index=True)
                        _last_idx_u = _p_ath_u.index[-1]
                        _lp_u = df_profilo.loc[_last_idx_u]
                        with st.form(f"frm_corr_mis_{_ath_sel_norm}"):
                            st.caption("Correggi ultima rilevazione misure dell'atleta:")
                            m1, m2, m3 = st.columns(3)
                            with m1:
                                cp_peso = st.number_input("Peso Corporeo (kg)", min_value=0.0, max_value=300.0, value=float(_lp_u.get("Peso Corporeo (kg)", 0.0) or 0.0), step=0.5, key=f"cp_peso_{_ath_sel_norm}")
                                cp_vita = st.number_input("Vita (cm)", min_value=0.0, max_value=250.0, value=float(_lp_u.get("Vita (cm)", 0.0) or 0.0), step=0.5, key=f"cp_vita_{_ath_sel_norm}")
                            with m2:
                                cp_fianchi = st.number_input("Fianchi (cm)", min_value=0.0, max_value=250.0, value=float(_lp_u.get("Fianchi (cm)", 0.0) or 0.0), step=0.5, key=f"cp_fianchi_{_ath_sel_norm}")
                                cp_torace = st.number_input("Torace (cm)", min_value=0.0, max_value=250.0, value=float(_lp_u.get("Torace (cm)", 0.0) or 0.0), step=0.5, key=f"cp_torace_{_ath_sel_norm}")
                            with m3:
                                cp_braccio = st.number_input("Braccio (cm)", min_value=0.0, max_value=150.0, value=float(_lp_u.get("Braccio (cm)", 0.0) or 0.0), step=0.5, key=f"cp_braccio_{_ath_sel_norm}")
                                cp_coscia = st.number_input("Coscia (cm)", min_value=0.0, max_value=200.0, value=float(_lp_u.get("Coscia (cm)", 0.0) or 0.0), step=0.5, key=f"cp_coscia_{_ath_sel_norm}")
                            cp_collo = st.number_input("Collo (cm)", min_value=0.0, max_value=120.0, value=float(_lp_u.get("Collo (cm)", 0.0) or 0.0), step=0.5, key=f"cp_collo_{_ath_sel_norm}")
                            cp_note = st.text_input("Note Misure", value=str(_lp_u.get("Note Misure", "") or ""), key=f"cp_note_{_ath_sel_norm}")
                            if st.form_submit_button("💾 Salva correzione misure", width="stretch"):
                                _coerce_numeric_cols(df_profilo, ['Peso Corporeo (kg)', 'Altezza (cm)', 'Fame (1-10)', 'Vita (cm)', 'Fianchi (cm)', 'Torace (cm)', 'Braccio (cm)', 'Coscia (cm)', 'Collo (cm)'])
                                df_profilo.loc[_last_idx_u, "Peso Corporeo (kg)"] = float(cp_peso)
                                df_profilo.loc[_last_idx_u, "Vita (cm)"] = float(cp_vita)
                                df_profilo.loc[_last_idx_u, "Fianchi (cm)"] = float(cp_fianchi)
                                df_profilo.loc[_last_idx_u, "Torace (cm)"] = float(cp_torace)
                                _coerce_numeric_cols(df_profilo, ['Peso Corporeo (kg)', 'Altezza (cm)', 'Fame (1-10)', 'Vita (cm)', 'Fianchi (cm)', 'Torace (cm)', 'Braccio (cm)', 'Coscia (cm)', 'Collo (cm)'])
                                df_profilo.loc[_last_idx_u, "Braccio (cm)"] = float(cp_braccio)
                                df_profilo.loc[_last_idx_u, "Coscia (cm)"] = float(cp_coscia)
                                df_profilo.loc[_last_idx_u, "Collo (cm)"] = float(cp_collo)
                                df_profilo.loc[_last_idx_u, "Note Misure"] = cp_note.strip()
                                salva_csv_sicuro(df_profilo, FILE_PROFILO)
                                st.success("Misure corrette e salvate.")
                                st.rerun()
                with t_u_sch:
                    if "df_scheda" in locals() and not df_scheda.empty and "Atleta" in df_scheda.columns:
                        _s_ath_u = df_scheda[df_scheda["Atleta"].astype(str).str.strip().str.lower() == _ath_sel_norm]
                        if not _s_ath_u.empty:
                            st.dataframe(_s_ath_u, width="stretch", hide_index=True)
                        else:
                            st.caption("Nessuna scheda assegnata a questo atleta.")
                    else:
                        st.caption("Tabella schede non disponibile.")
                with t_u_car:
                    if "df_dati" in locals() and not df_dati.empty and "Atleta" in df_dati.columns:
                        _d_ath_u = df_dati[df_dati["Atleta"].astype(str).str.strip().str.lower() == _ath_sel_norm]
                        if not _d_ath_u.empty:
                            st.dataframe(_d_ath_u.tail(30), width="stretch", hide_index=True)
                        else:
                            st.caption("Nessun carico registrato per questo atleta.")
                    if "df_diario" in locals() and not df_diario.empty and "Atleta" in df_diario.columns:
                        _di_ath_u = df_diario[df_diario["Atleta"].astype(str).str.strip().str.lower() == _ath_sel_norm]
                        if not _di_ath_u.empty:
                            st.markdown("**Diario sessioni**")
                            st.dataframe(_di_ath_u.tail(15), width="stretch", hide_index=True)
                with t_u_mac:
                    if "df_macros" in locals() and not df_macros.empty and "Atleta" in df_macros.columns:
                        _m_ath_u = df_macros[df_macros["Atleta"].astype(str).str.strip().str.lower() == _ath_sel_norm]
                        if not _m_ath_u.empty:
                            st.dataframe(_m_ath_u.tail(15), width="stretch", hide_index=True)
                        else:
                            st.caption("Nessun dato macros registrato per questo atleta.")
                    else:
                        st.caption("Tabella macros non disponibile.")
                with t_u_fil:
                    _found_files = []
                    for _fdir in (Path("documenti"), Path("allegati"), Path("uploads"), Path(".")):
                        if _fdir.exists() and _fdir.is_dir():
                            for _fp in _fdir.iterdir():
                                if _fp.is_file() and _ath_sel_norm in _fp.name.lower() and not _fp.name.endswith(".csv"):
                                    _found_files.append(str(_fp))
                    if _found_files:
                        for _ff in sorted(set(_found_files))[:20]:
                            st.write(f"- `{_ff}`")
                    else:
                        st.caption("Nessun file o allegato trovato per questo atleta.")


        st.markdown("### 🧑‍💼 Profilo Coach & Gestione Dati Atleta")
        with st.expander("🟢 Persone / Atleti (Vista Coach)", expanded=True):
            _coach_self = str(st.session_state.get("utente_attivo", st.session_state.get("utente", ""))).strip().lower()
            _ut_list = []
            if "df_utenti" in globals() and df_utenti is not None and not df_utenti.empty and "Username" in df_utenti.columns:
                _ut_list = sorted([
                    str(u).strip().lower()
                    for u in df_utenti["Username"].dropna().tolist()
                    if str(u).strip().lower() and str(u).strip().lower() != _coach_self
                    and str(u).strip().lower() not in {"coach", "coachrp", "admin", "staff", "__coach_profilo__"}
                ])
            if _ut_list:
                _righe_pers = []
                for _u in _ut_list:
                    _m_u = df_utenti["Username"].astype(str).str.strip().str.lower() == _u
                    _st_u = str(df_utenti.loc[_m_u, "Stato"].iloc[0]).strip() if _m_u.any() and "Stato" in df_utenti.columns else "Attivo"
                    _ult_dt = "-"
                    for _df_cand in [globals().get("df_profilo"), globals().get("df_dati")]:
                        if _df_cand is not None and not _df_cand.empty and "Atleta" in _df_cand.columns and "Data" in _df_cand.columns:
                            _sub_d = _df_cand[_df_cand["Atleta"].astype(str).str.strip().str.lower() == _u]
                            if not _sub_d.empty:
                                _ds = sorted([str(x).strip() for x in _sub_d["Data"].dropna().tolist() if str(x).strip()])
                                if _ds:
                                    _ult_dt = max(_ult_dt, _ds[-1]) if _ult_dt != "-" else _ds[-1]
                    _righe_pers.append({"Atleta": _u, "Stato": _st_u or "Attivo", "Ultima attività": _ult_dt})
                st.dataframe(_righe_pers, use_container_width=True, hide_index=True)
            else:
                st.info("Nessun atleta registrato al momento.")
        with st.expander("📩 Documenti & Foto Ricevuti dagli Atleti", expanded=True):
            _base_ric = Path("file_coach")
            _ric_items = []
            if _base_ric.exists() and _base_ric.is_dir():
                for _sub_a in sorted(_base_ric.iterdir(), key=lambda x: x.name.lower()):
                    if _sub_a.is_dir():
                        _da_dir = _sub_a / "da_atleta"
                        if _da_dir.exists() and _da_dir.is_dir():
                            for _fp_r in sorted(_da_dir.iterdir(), key=lambda x: x.stat().st_mtime, reverse=True):
                                if _fp_r.is_file():
                                    _ric_items.append((_sub_a.name, _fp_r))
            _drive_ric = _rp_elenco_file_drive()
            if _ric_items:
                for _idx_r, (_ath_r, _fp_r) in enumerate(_ric_items):
                    _c_r1, _c_r2 = st.columns([4, 1.2])
                    with _c_r1:
                        st.markdown(f"**{_ath_r.capitalize()}** — `{_fp_r.name}` *(locale)*")
                        if _fp_r.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}:
                            st.image(str(_fp_r), caption=f"{_ath_r}: {_fp_r.name}", use_container_width=True)
                    with _c_r2:
                        st.download_button(
                            label="⬇️ Scarica",
                            data=_fp_r.read_bytes(),
                            file_name=f"{_ath_r}_{_fp_r.name}",
                            key=f"coach_bacheca_dl_{_ath_r}_{_idx_r}_{_fp_r.name}",
                            use_container_width=True,
                        )
            if _drive_ric:
                st.markdown("**☁️ Archiviati su Google Drive:**")
                for _idx_d, _df_item in enumerate(_drive_ric):
                    _dc1, _dc2 = st.columns([4, 1.2])
                    with _dc1:
                        _dt_lbl = f" · {str(_df_item.get('created', ''))[:10]}" if _df_item.get("created") else ""
                        st.markdown(f"**{str(_df_item.get('atleta', '')).capitalize()}** — `{_df_item.get('name', 'file')}`{_dt_lbl}")
                    with _dc2:
                        if _df_item.get("url"):
                            st.link_button("🔗 Apri Drive", _df_item["url"], use_container_width=True)
            if not _ric_items and not _drive_ric:
                st.info("Nessun file ricevuto in locale (`file_coach/<atleta>/da_atleta`) né su Google Drive.")
        with st.expander("📸 Il mio Profilo Coach (Foto, Email & Contatti)", expanded=False):
            _cp = _carica_profilo_coach()
            if _cp.get("avatar_b64"):
                st.markdown(f'<div style="margin-bottom:8px;"><img src="{_normalizza_avatar_src(_cp["avatar_b64"])}" style="width:84px;height:84px;border-radius:50%;object-fit:cover;" /></div>', unsafe_allow_html=True)
            with st.form("form_coach_prof_save"):
                a1, a2 = st.columns(2)
                with a1:
                    cn = st.text_input("Nome / Brand", value=_cp.get("nome", "RP Coaching"))
                    ce = st.text_input("Email Coach", value=_cp.get("email", ""))
                    cw = st.text_input("WhatsApp (con prefisso)", value=_cp.get("whatsapp", ""))
                with a2:
                    ct = st.text_input("Ruolo / Qualifica", value=_cp.get("titolo", "Performance & Coaching"))
                    ci = st.text_input("Instagram (senza @)", value=_cp.get("instagram", ""))
                    cf = st.file_uploader("Foto profilo Coach", type=["png", "jpg", "jpeg", "webp"], key="coach_foto_up")
                cb = st.text_area("Bio / Info", value=_cp.get("bio", ""), height=70)
                if st.form_submit_button("💾 Salva Profilo Coach", use_container_width=True):
                    _av = _cp.get("avatar_b64", "")
                    if cf is not None:
                        _av = _componi_avatar_base64(cf)
                    _salva_profilo_coach({
                        "nome": cn.strip() or "RP Coaching",
                        "titolo": ct.strip() or "Performance & Coaching",
                        "bio": cb.strip(),
                        "email": ce.strip(),
                        "whatsapp": cw.strip(),
                        "instagram": ci.strip().lstrip("@"),
                        "avatar_b64": _av,
                    })
                    st.success("Profilo coach salvato!")
                    st.rerun()

        with st.expander("📐 Gestione Dati Atleta & Misure", expanded=False):
            _coach_id = str(st.session_state.get("utente_attivo", st.session_state.get("utente", ""))).strip().lower()
            _aths = sorted([
                u for u in df_utenti["Username"].dropna().astype(str).str.strip().str.lower().unique().tolist()
                if u and u != _coach_id and u not in {"coach", "coachrp", "admin"}
            ]) if not df_utenti.empty else []
            if _aths:
                _asel = st.selectbox("Atleta", _aths, key="sel_ath_mis_coach")
                _mu = df_utenti["Username"].astype(str).str.strip().str.lower() == _asel
                _em_v = str(df_utenti.loc[_mu, "Email"].iloc[0]).strip() if _mu.any() and "Email" in df_utenti.columns else ""
                _st_v = str(df_utenti.loc[_mu, "Stato"].iloc[0]).strip() if _mu.any() and "Stato" in df_utenti.columns else "Attivo"
                _pr_a = df_profilo[df_profilo["Atleta"] == _asel] if not df_profilo.empty else pd.DataFrame(columns=COLONNE_PROFILO)
                _lp = _pr_a.iloc[-1] if not _pr_a.empty else pd.Series(dtype="object")
                with st.form(f"frm_mis_coach_{_asel}"):
                    g1, g2, g3 = st.columns(3)
                    with g1:
                        gst = st.selectbox("Stato", ["Attivo", "In Attesa", "Sospeso"], index=["Attivo", "In Attesa", "Sospeso"].index(_st_v) if _st_v in ["Attivo", "In Attesa", "Sospeso"] else 0)
                    with g2:
                        gem = st.text_input("Email atleta", value=_em_v)
                    with g3:
                        gpe = st.number_input("Peso (kg)", min_value=0.0, max_value=300.0, value=float(_lp.get("Peso Corporeo (kg)", 0.0) or 0.0), step=0.5)
                    m1, m2, m3 = st.columns(3)
                    with m1:
                        gvi = st.number_input("Vita (cm)", min_value=0.0, max_value=250.0, value=float(_lp.get("Vita (cm)", 0.0) or 0.0), step=0.5)
                        gbr = st.number_input("Braccio (cm)", min_value=0.0, max_value=150.0, value=float(_lp.get("Braccio (cm)", 0.0) or 0.0), step=0.5)
                    with m2:
                        gfi = st.number_input("Fianchi (cm)", min_value=0.0, max_value=250.0, value=float(_lp.get("Fianchi (cm)", 0.0) or 0.0), step=0.5)
                        gco = st.number_input("Coscia (cm)", min_value=0.0, max_value=200.0, value=float(_lp.get("Coscia (cm)", 0.0) or 0.0), step=0.5)
                    with m3:
                        gto = st.number_input("Torace (cm)", min_value=0.0, max_value=250.0, value=float(_lp.get("Torace (cm)", 0.0) or 0.0), step=0.5)
                        gkl = st.number_input("Collo (cm)", min_value=0.0, max_value=120.0, value=float(_lp.get("Collo (cm)", 0.0) or 0.0), step=0.5)
                    gnt = st.text_input("Note misure", value=str(_lp.get("Note Misure", "") or ""))
                    if st.form_submit_button("💾 Salva dati & misure atleta", use_container_width=True):
                        if _mu.any():
                            df_utenti.loc[_mu, "Stato"] = gst
                            if "Email" in df_utenti.columns:
                                df_utenti.loc[_mu, "Email"] = gem.strip()
                            salva_csv_sicuro(df_utenti, FILE_UTENTI)
                        _nr = pd.DataFrame([[
                            _asel, str(datetime.date.today()), str(_lp.get("Settimana", "Settimana 1") or "Settimana 1"),
                            float(gpe), int(_lp.get("Altezza (cm)", 0) or 0), int(_lp.get("Fame (1-10)", 0) or 0),
                            str(_lp.get("Problemi Digestivi", "") or ""), str(_lp.get("Dettagli Digestione / Alimentazione", "") or ""),
                            float(gvi), float(gfi), float(gto), float(gbr), float(gco), float(gkl), gnt.strip(),
                        ]], columns=COLONNE_PROFILO)
                        df_profilo = pd.concat([df_profilo, _nr], ignore_index=True)
                        salva_csv_sicuro(df_profilo, FILE_PROFILO)
                        st.success(f"Salvati dati e misure per {_asel}!")
                        st.rerun()
            else:
                st.info("Nessun atleta registrato.")

        if vista_coach.startswith("📖"):
            st.caption("Clicca sull'icona dell'atleta per aprire o chiudere tutto il suo percorso di allenamento.")
            for ath_g, grp_ath in df_coach.groupby("Atleta", sort=True):
                n_serie_ath = len(grp_ath)
                n_sett_ath = grp_ath["Settimana"].nunique() if "Settimana" in grp_ath.columns else 0
                n_sess_ath = grp_ath["Sessione"].nunique() if "Sessione" in grp_ath.columns else 0
                diario_ath = df_diario[df_diario["Atleta"] == ath_g]
                scheda_ath = df_scheda[df_scheda["Atleta"].astype(str).str.strip().str.lower() == str(ath_g).strip().lower()]
                with st.expander(
                    f"🏋️ {ath_g.capitalize()}  ·  {n_sett_ath} sett · {n_sess_ath} sessioni · {n_serie_ath} serie",
                    expanded=False,
                ):
                    render_allenamento_leggibile(grp_ath, diario_ath, scheda_ath)
        else:
            st.dataframe(
                df_coach.sort_values(
                    by=["Data", "Sessione", "N_Serie"], ascending=[False, True, True]
                ),
                use_container_width=True,
                hide_index=True,
            )

        st.divider()
        st.markdown("#### 📈 Confronto Settimana su Settimana (Bacheca Coach)")
        _df_cmp_base = df_dati.copy()
        if filtro_atleta != "Tutti gli atleti":
            _df_cmp_base = _df_cmp_base[_df_cmp_base["Atleta"] == filtro_atleta]
        if filtro_es != "Tutti gli esercizi":
            _df_cmp_base = _df_cmp_base[_df_cmp_base["Esercizio"] == filtro_es]
        if not _df_cmp_base.empty and "Settimana" in _df_cmp_base.columns:
            _cmp_w = _df_cmp_base.copy()
            _cmp_w["_kg"] = pd.to_numeric(_cmp_w["Peso (kg)"], errors="coerce").fillna(0.0)
            _cmp_w["_ser"] = pd.to_numeric(_cmp_w["Serie"], errors="coerce").fillna(1.0)
            _cmp_w["_rp"] = pd.to_numeric(_cmp_w["Ripetizioni"], errors="coerce").fillna(0.0)
            _cmp_w["_vol"] = _cmp_w["_kg"] * _cmp_w["_ser"] * _cmp_w["_rp"]
            _cmp_w["_1rm"] = _cmp_w.apply(lambda r: calcola_1rm(r["_kg"], r["_rp"]), axis=1)
            _cmp_w["_w_num"] = pd.to_numeric(
                _cmp_w["Settimana"].astype(str).str.extract(r"(\d+)")[0], errors="coerce"
            )
            _grp_cols_w = ["Settimana", "_w_num"]
            if filtro_atleta == "Tutti gli atleti":
                _grp_cols_w = ["Atleta", "Settimana", "_w_num"]
            _agg_w = (
                _cmp_w.groupby(_grp_cols_w, as_index=False)
                .agg(
                    Max_Kg=("_kg", "max"),
                    Volume_Kg=("_vol", "sum"),
                    Rip_Totali=("_rp", "sum"),
                    Max_1RM_St=("_1rm", "max"),
                    Serie_Count=("_kg", "count"),
                )
            )
            if filtro_atleta == "Tutti gli atleti":
                _agg_w = _agg_w.sort_values(by=["Atleta", "_w_num", "Settimana"], ascending=[True, True, True])
                _agg_w["Delta_Vol_Kg"] = _agg_w.groupby("Atleta")["Volume_Kg"].diff().round(1)
                _agg_w["Delta_MaxKg"] = _agg_w.groupby("Atleta")["Max_Kg"].diff().round(1)
            else:
                _agg_w = _agg_w.sort_values(by=["_w_num", "Settimana"], ascending=[True, True])
                _agg_w["Delta_Vol_Kg"] = _agg_w["Volume_Kg"].diff().round(1)
                _agg_w["Delta_MaxKg"] = _agg_w["Max_Kg"].diff().round(1)

            _show_w = _agg_w.drop(columns=["_w_num"])
            _show_w["Volume_Kg"] = _show_w["Volume_Kg"].round(1)
            _show_w["Max_Kg"] = _show_w["Max_Kg"].round(1)
            _show_w["Max_1RM_St"] = _show_w["Max_1RM_St"].round(1)
            st.dataframe(_show_w, use_container_width=True, hide_index=True)

            if filtro_atleta != "Tutti gli atleti":
                _w_list = _agg_w["Settimana"].astype(str).tolist()
                if len(_w_list) >= 2:
                    _w_curr = st.selectbox("Settimana attuale", _w_list, index=len(_w_list) - 1, key="coach_w_curr")
                    _w_prev_opts = [w for w in _w_list if w != _w_curr]
                    _w_prev = st.selectbox("Confronta con settimana", _w_prev_opts, index=len(_w_prev_opts) - 1, key="coach_w_prev")
                    _r_curr = _agg_w[_agg_w["Settimana"].astype(str) == _w_curr].iloc[0]
                    _r_prev = _agg_w[_agg_w["Settimana"].astype(str) == _w_prev].iloc[0]
                    _k1, _k2, _k3 = st.columns(3)
                    with _k1:
                        st.metric(
                            f"Carico max ({_w_curr})",
                            f"{_r_curr['Max_Kg']:g} kg",
                            f"{(_r_curr['Max_Kg'] - _r_prev['Max_Kg']):+.1f} kg vs {_w_prev}",
                        )
                    with _k2:
                        st.metric(
                            f"Volume ({_w_curr})",
                            f"{_r_curr['Volume_Kg']:g} kg",
                            f"{(_r_curr['Volume_Kg'] - _r_prev['Volume_Kg']):+.1f} kg vs {_w_prev}",
                        )
                    with _k3:
                        st.metric(
                            f"1RM stimato ({_w_curr})",
                            f"{_r_curr['Max_1RM_St']:g} kg",
                            f"{(_r_curr['Max_1RM_St'] - _r_prev['Max_1RM_St']):+.1f} kg vs {_w_prev}",
                        )
        else:
            st.info("Nessun dato settimanale disponibile per il confronto selezionato.")

        csv_completo = df_coach.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="📥 Esporta Registro Carichi (CSV)",
            data=csv_completo,
            file_name="registro_carichi_rp_coaching.csv",
            mime="text/csv",
        )

        import io, zipfile
        zip_buf = io.BytesIO()
        csv_files = [
            FILE_UTENTI,
            FILE_DATI,
            FILE_DIARIO,
            FILE_PROFILO,
            FILE_SCHEDA,
            FILE_MACROS,
            FILE_CHAT,
        ]
        with zipfile.ZipFile(zip_buf, "w", zipfile.ZIP_DEFLATED) as zf:
            for fname in csv_files:
                if os.path.exists(fname):
                    zf.write(fname, arcname=f"csv/{fname}")
            if os.path.isdir("file_coach"):
                for root, _, files in os.walk("file_coach"):
                    for file in files:
                        full_path = os.path.join(root, file)
                        rel_path = os.path.relpath(full_path, ".")
                        zf.write(full_path, arcname=rel_path)
        zip_buf.seek(0)
        st.download_button(
            label="📦 Scarica Backup Completo (ZIP)",
            data=zip_buf.getvalue(),
            file_name="backup_rp_coaching.zip",
            mime="application/zip",
        )
    else:
        st.info("Nessun carico registrato dagli atleti finora.")

    st.divider()
    with st.expander("🥗 Macros Atleti — Visualizza e Modifica", expanded=False):
        if tutti_atleti_coach:
            if not df_macros.empty:
                righe_riep = []
                for _ath_m in tutti_atleti_coach:
                    _sub_m = df_macros[df_macros["Atleta"] == _ath_m]
                    if not _sub_m.empty:
                        _um = _sub_m.iloc[-1]
                        righe_riep.append(
                            {
                                "Atleta": _ath_m,
                                "Obiettivo": _um["Obiettivo"],
                                "Calorie (kcal)": int(_um["Calorie (kcal)"]),
                                "Proteine (g)": int(_um["Proteine (g)"]),
                                "Carboidrati (g)": int(_um["Carboidrati (g)"]),
                                "Grassi (g)": int(_um["Grassi (g)"]),
                                "Acqua (L)": float(_um["Acqua (L)"]),
                                "Note": _um["Note Nutrizionali"],
                            }
                        )
                    else:
                        righe_riep.append(
                            {
                                "Atleta": _ath_m,
                                "Obiettivo": "Non impostato",
                                "Calorie (kcal)": 0,
                                "Proteine (g)": 0,
                                "Carboidrati (g)": 0,
                                "Grassi (g)": 0,
                                "Acqua (L)": 2.5,
                                "Note": "",
                            }
                        )
                st.dataframe(pd.DataFrame(righe_riep), use_container_width=True, hide_index=True)

            ath_sel_mac = st.selectbox(
                "Seleziona atleta da modificare",
                tutti_atleti_coach,
                key="coach_sel_macros_ath",
            )
            sub_cur = df_macros[df_macros["Atleta"] == ath_sel_mac]
            cur_on = sub_cur[sub_cur["Tipo Giorno"].str.lower() == "giorno on"]
            cur_off = sub_cur[sub_cur["Tipo Giorno"].str.lower() == "giorno off"]
            ha_on_off_1 = not cur_on.empty or not cur_off.empty
            cur_m = cur_on.iloc[-1] if not cur_on.empty else (sub_cur.iloc[-1] if not sub_cur.empty else None)
            cur_m_off = cur_off.iloc[-1] if not cur_off.empty else cur_m

            mod_mac_1 = st.radio(
                "Modalità macro",
                ["Macros unici", "Giorno ON e Giorno OFF"],
                index=1 if ha_on_off_1 else 0,
                horizontal=True,
                key=f"rad_mac_1_{ath_sel_mac}",
            )

            with st.form(f"form_coach_macros_{ath_sel_mac}"):
                cm_ob = st.text_input(
                    "Obiettivo nutrizionale",
                    value=str(cur_m["Obiettivo"]) if cur_m is not None else "Mantenimento / Ricomposizione",
                )
                if mod_mac_1 == "Giorno ON e Giorno OFF":
                    st.caption("⚡ Giorno ON")
                cm1, cm2, cm3, cm4, cm5 = st.columns(5)
                with cm1:
                    cm_kcal = st.number_input("Calorie (kcal)", min_value=0, max_value=10000, step=50, value=int(cur_m["Calorie (kcal)"]) if cur_m is not None else 2200)
                with cm2:
                    cm_pro = st.number_input("Proteine (g)", min_value=0, max_value=600, step=5, value=int(cur_m["Proteine (g)"]) if cur_m is not None else 160)
                with cm3:
                    cm_cho = st.number_input("Carboidrati (g)", min_value=0, max_value=1200, step=10, value=int(cur_m["Carboidrati (g)"]) if cur_m is not None else 240)
                with cm4:
                    cm_fat = st.number_input("Grassi (g)", min_value=0, max_value=400, step=5, value=int(cur_m["Grassi (g)"]) if cur_m is not None else 65)
                with cm5:
                    cm_wat = st.number_input("Acqua (L)", min_value=0.0, max_value=15.0, step=0.5, value=float(cur_m["Acqua (L)"]) if cur_m is not None else 3.0)

                if mod_mac_1 == "Giorno ON e Giorno OFF":
                    st.caption("🛌 Giorno OFF")
                    off1, off2, off3, off4, off5 = st.columns(5)
                    with off1:
                        cm_kcal_off = st.number_input("Calorie OFF (kcal)", min_value=0, max_value=10000, step=50, value=int(cur_m_off["Calorie (kcal)"]) if cur_m_off is not None else 1900)
                    with off2:
                        cm_pro_off = st.number_input("Proteine OFF (g)", min_value=0, max_value=600, step=5, value=int(cur_m_off["Proteine (g)"]) if cur_m_off is not None else 160)
                    with off3:
                        cm_cho_off = st.number_input("Carboidrati OFF (g)", min_value=0, max_value=1200, step=10, value=int(cur_m_off["Carboidrati (g)"]) if cur_m_off is not None else 170)
                    with off4:
                        cm_fat_off = st.number_input("Grassi OFF (g)", min_value=0, max_value=400, step=5, value=int(cur_m_off["Grassi (g)"]) if cur_m_off is not None else 65)
                    with off5:
                        cm_wat_off = st.number_input("Acqua OFF (L)", min_value=0.0, max_value=15.0, step=0.5, value=float(cur_m_off["Acqua (L)"]) if cur_m_off is not None else 3.0)

                cm_note = st.text_input(
                    "Note nutrizionali per l'atleta",
                    value=str(cur_m["Note Nutrizionali"]) if cur_m is not None else "",
                )
                if st.form_submit_button("💾 Salva Macros Atleta", use_container_width=True):
                    ts_now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
                    ob_v = cm_ob.strip() or "Mantenimento / Ricomposizione"
                    if mod_mac_1 == "Giorno ON e Giorno OFF":
                        righe_nuove = [
                            [ath_sel_mac, "Giorno ON", ob_v, int(cm_kcal), int(cm_pro), int(cm_cho), int(cm_fat), float(cm_wat), ts_now, cm_note.strip()],
                            [ath_sel_mac, "Giorno OFF", ob_v, int(cm_kcal_off), int(cm_pro_off), int(cm_cho_off), int(cm_fat_off), float(cm_wat_off), ts_now, cm_note.strip()],
                        ]
                    else:
                        righe_nuove = [
                            [ath_sel_mac, "Macros", ob_v, int(cm_kcal), int(cm_pro), int(cm_cho), int(cm_fat), float(cm_wat), ts_now, cm_note.strip()],
                        ]
                    nuova_riga_mac = pd.DataFrame(righe_nuove, columns=COLONNE_MACROS)
                    df_macros_agg = pd.concat(
                        [df_macros[df_macros["Atleta"] != ath_sel_mac], nuova_riga_mac],
                        ignore_index=True,
                    )[COLONNE_MACROS]
                    salva_csv_sicuro(df_macros_agg, FILE_MACROS)
                    st.success(f"Macros aggiornati e salvati per {ath_sel_mac}.")
                    st.rerun()
        else:
            st.info("Nessun atleta registrato al momento.")

    st.divider()
    _vc = ['✏️ Modifica / Elimina Dati Atleta', '📄 Scheda & Macros Atleta', '💬 Feedback & Benessere', '✅ Approvazioni, Rinnovi & Espulsione']
    if "nav_coach_attiva" not in st.session_state:
        st.session_state["nav_coach_attiva"] = None
    @st.fragment
    def _rp_coach_nav_bar():
        _cur = st.session_state.get("nav_coach_attiva")
        for _r in range(0, len(_vc), 2):
            _cs = st.columns(2)
            for _c in range(2):
                if _r + _c < len(_vc):
                    _it = _vc[_r + _c]; _on = (_cur == _it)
                    with _cs[_c]:
                        if st.button(("▼ " if _on else "▶ ") + _it, key=f"bc_{_r + _c}", use_container_width=True, type="primary" if _on else "secondary"):
                            st.session_state["nav_coach_attiva"] = None if _on else _it; st.rerun()
    _rp_coach_nav_bar()
    _att_c = st.session_state.get("nav_coach_attiva")
    _idx_c = _vc.index(_att_c) if _att_c in _vc else None
    if _idx_c == 0:
            st.markdown("#### Modifica o elimina i dati registrati di un atleta")
            if not tutti_atleti_coach:
                st.info("Nessun atleta disponibile da gestire.")
            else:
                ath_edit = st.selectbox(
                    "Seleziona atleta per modificare o eliminare dati",
                    tutti_atleti_coach,
                    key="sel_ath_edit_data",
                )
                row_u_ed = df_utenti[df_utenti["Username"] == ath_edit]
                _g_ed_raw = pd.to_numeric(str(row_u_ed.iloc[0].get("GiorniSettimana", 4) or "4").replace(",", ".").strip(), errors="coerce") if not row_u_ed.empty else 4
                _g_ed_safe = int(float(_g_ed_raw)) if pd.notna(_g_ed_raw) else 4
                g_ed = _g_ed_safe if not row_u_ed.empty else 4

                sub_ed1, sub_ed2, sub_ed3 = st.tabs(
                    ["🏋️ Serie / Carichi", "🩺 Diario Sessione", "⚖️ Peso & Digestione"]
                )

                with sub_ed1:
                    sub_dati = df_dati[df_dati["Atleta"] == ath_edit].sort_values(
                        by=["Data", "Sessione", "Esercizio", "N_Serie"],
                        ascending=[False, True, True, True],
                    )
                    if sub_dati.empty:
                        st.caption("Nessuna serie registrata per questo atleta.")
                    else:
                        etichette_serie = {
                            int(idx): (
                                f"#{int(idx)} · {r['Data']} · {r['Sessione']} · "
                                f"{r['Esercizio']} · S{int(r['N_Serie'])}: "
                                f"{float(r['Peso (kg)']):g} kg x {int(r['Ripetizioni'])} rip ({r['RPE / RIR']})"
                            )
                            for idx, r in sub_dati.iterrows()
                        }
                        etichette_serie = {
                            int(idx): f"#{int(idx)} · {r['Data']} · {r['Sessione']} · {r['Esercizio']} · S{int(r['N_Serie'])}: {float(r['Peso (kg)']):g} kg x {int(r['Ripetizioni'])} rip"
                            for idx, r in sub_dati.iterrows()
                        }
                        idx_sel_s = st.selectbox(
                            "Seleziona serie da modificare o eliminare",
                            options=list(etichette_serie.keys()),
                            format_func=lambda k, m=etichette_serie: m.get(k, str(k)),
                            key="sel_row_serie_coach",
                        )
                        r_cur = df_dati.loc[idx_sel_s]

                        with st.form("form_coach_edit_serie"):
                            e1, e2, e3 = st.columns([2, 1.5, 1.5])
                            with e1:
                                ed_data = st.text_input(
                                    "Data (AAAA-MM-GG)", value=str(r_cur["Data"])
                                )
                            with e2:
                                ed_sess = st.text_input(
                                    "Sessione", value=str(r_cur["Sessione"])
                                )
                            with e3:
                                ed_n_ser = st.number_input(
                                    "N° Serie",
                                    min_value=1,
                                    step=1,
                                    value=int(r_cur["N_Serie"]),
                                )

                            e4, e5, e6, e7 = st.columns([2.2, 1.2, 1.2, 1.6])
                            with e4:
                                ed_es = st.text_input(
                                    "Esercizio", value=str(r_cur["Esercizio"])
                                )
                            with e5:
                                ed_peso = st.number_input(
                                    "Peso (kg)",
                                    min_value=0.0,
                                    step=0.5,
                                    value=float(r_cur["Peso (kg)"]),
                                )
                            with e6:
                                ed_reps = st.number_input(
                                    "Ripetizioni",
                                    min_value=1,
                                    step=1,
                                    value=max(1, int(r_cur["Ripetizioni"])),
                                )
                            with e7:
                                rpe_cur = str(r_cur["RPE / RIR"])
                                rpe_list = (
                                    OPZIONI_RPE
                                    if rpe_cur in OPZIONI_RPE
                                    else [rpe_cur] + OPZIONI_RPE
                                )
                                ed_rpe = st.selectbox("RPE / RIR", rpe_list, index=0, key="wf_rpe_rir_2379")

                            ed_note = st.text_input("Note", value=str(r_cur["Note"]))

                            b_salva_s, b_elim_s = st.columns(2)
                            with b_salva_s:
                                salva_s = st.form_submit_button(
                                    "💾 Salva modifiche serie", use_container_width=True
                                )
                            with b_elim_s:
                                elim_s = st.form_submit_button(
                                    "🗑️ Elimina questa serie", use_container_width=True
                                )

                            if salva_s:
                                df_dati.loc[idx_sel_s, "Data"] = ed_data.strip()
                                df_dati.loc[idx_sel_s, "Sessione"] = ed_sess.strip()
                                _coerce_numeric_cols(df_dati, ['Peso (kg)', 'Ripetizioni', '1RM Stimato (kg)', 'Serie', 'N_Serie'])
                                df_dati.loc[idx_sel_s, "N_Serie"] = int(ed_n_ser)
                                df_dati.loc[idx_sel_s, "Esercizio"] = ed_es.strip()
                                df_dati.loc[idx_sel_s, "Peso (kg)"] = float(ed_peso)
                                df_dati.loc[idx_sel_s, "Ripetizioni"] = int(ed_reps)
                                df_dati.loc[idx_sel_s, "RPE / RIR"] = ed_rpe
                                _coerce_numeric_cols(df_dati, ['Peso (kg)', 'Ripetizioni', '1RM Stimato (kg)', 'Serie', 'N_Serie'])
                                df_dati.loc[idx_sel_s, "1RM Stimato (kg)"] = calcola_1rm(
                                    ed_peso, ed_reps
                                )
                                df_dati.loc[idx_sel_s, "Note"] = ed_note.strip()
                                df_dati, df_diario, df_profilo = riallinea_settimane_atleta(
                                    df_dati, df_diario, df_profilo, ath_edit, g_ed
                                )
                                salva_csv_sicuro(df_dati, FILE_DATI)
                                st.success("Serie aggiornata con successo!")
                                st.rerun()

                            if elim_s:
                                df_dati = df_dati.drop(idx_sel_s).reset_index(drop=True)
                                df_dati, df_diario, df_profilo = riallinea_settimane_atleta(
                                    df_dati, df_diario, df_profilo, ath_edit, g_ed
                                )
                                salva_csv_sicuro(df_dati, FILE_DATI)
                                st.success("Serie eliminata!")
                                st.rerun()

                with sub_ed2:
                    sub_diario = df_diario[df_diario["Atleta"] == ath_edit].sort_values(
                        by="Data", ascending=False
                    )
                    if sub_diario.empty:
                        st.caption("Nessun feedback di sessione registrato per questo atleta.")
                    else:
                        etichette_diario = {
                            int(idx): (
                                f"#{int(idx)} · {r['Data']} · {r['Sessione']} · "
                                f"Voto {int(r['Voto Allenamento'])}/10 · Fatica {int(r['Fatica'])}/10"
                            )
                            for idx, r in sub_diario.iterrows()
                        }
                        etichette_diario = {
                            int(idx): f"#{int(idx)} · {r['Data']} · {r['Sessione']} · Voto {int(r['Voto Allenamento'])}/10 · Fatica {int(r['Fatica'])}/10"
                            for idx, r in sub_diario.iterrows()
                        }
                        idx_sel_d = st.selectbox(
                            "Seleziona feedback da modificare o eliminare",
                            options=list(etichette_diario.keys()),
                            format_func=lambda k, m=etichette_diario: m.get(k, str(k)),
                            key="sel_row_diario_coach",
                        )
                        r_d = df_diario.loc[idx_sel_d]
                        with st.form("form_coach_edit_diario"):
                            d1, d2 = st.columns(2)
                            with d1:
                                ed_d_data = st.text_input("Data", value=str(r_d["Data"]))
                            with d2:
                                ed_d_sess = st.text_input(
                                    "Sessione", value=str(r_d["Sessione"])
                                )
                            dv1, dv2, dv3, dv4 = st.columns(4)
                            with dv1:
                                ed_voto = st.slider(
                                    "Voto", 1, 10, max(1, int(r_d["Voto Allenamento"]))
                                )
                            with dv2:
                                ed_fat = st.slider(
                                    "Fatica", 1, 10, max(1, int(r_d["Fatica"]))
                                )
                            with dv3:
                                ed_str = st.slider(
                                    "Stress", 1, 10, max(1, int(r_d["Stress"]))
                                )
                            with dv4:
                                ed_son = st.slider(
                                    "Sonno", 1, 10, max(1, int(r_d["Sonno"]))
                                )
                            ed_nota_c = st.text_area(
                                "Note Coach", value=str(r_d["Note Coach"])
                            )
                            bd_s, bd_e = st.columns(2)
                            with bd_s:
                                salva_d = st.form_submit_button(
                                    "💾 Salva feedback", use_container_width=True
                                )
                            with bd_e:
                                elim_d = st.form_submit_button(
                                    "🗑️ Elimina feedback", use_container_width=True
                                )
                            if salva_d:
                                df_diario.loc[idx_sel_d, "Data"] = ed_d_data.strip()
                                df_diario.loc[idx_sel_d, "Sessione"] = ed_d_sess.strip()
                                _coerce_numeric_cols(df_diario, ['Voto Allenamento', 'Fatica', 'Stress', 'Sonno'])
                                df_diario.loc[idx_sel_d, "Voto Allenamento"] = int(ed_voto)
                                df_diario.loc[idx_sel_d, "Fatica"] = int(ed_fat)
                                df_diario.loc[idx_sel_d, "Stress"] = int(ed_str)
                                df_diario.loc[idx_sel_d, "Sonno"] = int(ed_son)
                                df_diario.loc[idx_sel_d, "Note Coach"] = ed_nota_c.strip()
                                salva_csv_sicuro(df_diario, FILE_DIARIO)
                                st.success("Feedback aggiornato!")
                                st.rerun()
                            if elim_d:
                                df_diario = df_diario.drop(idx_sel_d).reset_index(drop=True)
                                salva_csv_sicuro(df_diario, FILE_DIARIO)
                                st.success("Feedback eliminato!")
                                st.rerun()

                with sub_ed3:
                    sub_prof = df_profilo[df_profilo["Atleta"] == ath_edit].sort_values(
                        by="Data", ascending=False
                    )
                    if sub_prof.empty:
                        st.caption("Nessun check fisico/digestivo per questo atleta.")
                    else:
                        etichette_prof = {
                            int(idx): (
                                f"#{int(idx)} · {r['Data']} · {float(r['Peso Corporeo (kg)']):g} kg · "
                                f"{r['Problemi Digestivi']}"
                            )
                            for idx, r in sub_prof.iterrows()
                        }
                        etichette_prof = {
                            int(idx): f"#{int(idx)} · {r['Data']} · {float(r['Peso Corporeo (kg)']):g} kg · {r['Problemi Digestivi']}"
                            for idx, r in sub_prof.iterrows()
                        }
                        idx_sel_p = st.selectbox(
                            "Seleziona check da modificare o eliminare",
                            options=list(etichette_prof.keys()),
                            format_func=lambda k, m=etichette_prof: m.get(k, str(k)),
                            key="sel_row_prof_coach",
                        )
                        r_p = df_profilo.loc[idx_sel_p]
                        with st.form("form_coach_edit_prof"):
                            ep1, ep2, ep3 = st.columns(3)
                            with ep1:
                                ed_p_data = st.text_input("Data", value=str(r_p["Data"]))
                            with ep2:
                                ed_p_peso = st.number_input(
                                    "Peso (kg)",
                                    min_value=30.0,
                                    max_value=250.0,
                                    step=0.1,
                                    value=float(r_p["Peso Corporeo (kg)"]),
                                )
                            with ep3:
                                ed_p_alt = st.number_input(
                                    "Altezza (cm)",
                                    min_value=120,
                                    max_value=230,
                                    step=1,
                                    value=max(120, int(r_p["Altezza (cm)"])),
                                )
                            ep4, ep5 = st.columns([1.2, 1.8])
                            with ep4:
                                ed_p_fame = st.slider(
                                    "Fame (1-10)", 1, 10, max(1, int(r_p["Fame (1-10)"]))
                                )
                            with ep5:
                                ed_p_dig = st.text_input(
                                    "Problemi Digestivi", value=str(r_p["Problemi Digestivi"])
                                )
                            ed_p_det = st.text_area(
                                "Dettagli", value=str(r_p["Dettagli Digestione / Alimentazione"])
                            )
                            bp_s, bp_e = st.columns(2)
                            with bp_s:
                                salva_p = st.form_submit_button(
                                    "💾 Salva check", use_container_width=True
                                )
                            with bp_e:
                                elim_p = st.form_submit_button(
                                    "🗑️ Elimina check", use_container_width=True
                                )
                            if salva_p:
                                df_profilo.loc[idx_sel_p, "Data"] = ed_p_data.strip()
                                _coerce_numeric_cols(df_profilo, ['Peso Corporeo (kg)', 'Altezza (cm)', 'Fame (1-10)', 'Vita (cm)', 'Fianchi (cm)', 'Torace (cm)', 'Braccio (cm)', 'Coscia (cm)', 'Collo (cm)'])
                                df_profilo.loc[idx_sel_p, "Peso Corporeo (kg)"] = float(
                                    ed_p_peso
                                )
                                df_profilo.loc[idx_sel_p, "Altezza (cm)"] = int(ed_p_alt)
                                _coerce_numeric_cols(df_profilo, ['Peso Corporeo (kg)', 'Altezza (cm)', 'Fame (1-10)', 'Vita (cm)', 'Fianchi (cm)', 'Torace (cm)', 'Braccio (cm)', 'Coscia (cm)', 'Collo (cm)'])
                                df_profilo.loc[idx_sel_p, "Fame (1-10)"] = int(ed_p_fame)
                                df_profilo.loc[idx_sel_p, "Problemi Digestivi"] = (
                                    ed_p_dig.strip()
                                )
                                df_profilo.loc[
                                    idx_sel_p, "Dettagli Digestione / Alimentazione"
                                ] = ed_p_det.strip()
                                salva_csv_sicuro(df_profilo, FILE_PROFILO)
                                st.success("Check aggiornato!")
                                st.rerun()
                            if elim_p:
                                df_profilo = df_profilo.drop(idx_sel_p).reset_index(drop=True)
                                salva_csv_sicuro(df_profilo, FILE_PROFILO)
                                st.success("Check eliminato!")
                                st.rerun()

        # --- TAB COACH 2: CARICA E MODIFICA SCHEDA & MACROS ATLETA ---
    elif _idx_c == 1:
            if not tutti_atleti_coach:
                st.info("Nessun atleta registrato a cui assegnare scheda o macro.")
            else:
                ath_plan = st.selectbox(
                    "Seleziona atleta per Scheda & Macros",
                    tutti_atleti_coach,
                    key="sel_ath_plan_coach",
                )
                row_u_pl = df_utenti[df_utenti["Username"] == ath_plan]
                g_pl = _safe_int(row_u_pl.iloc[0]["GiorniSettimana"], 4) if not row_u_pl.empty else 4
                with st.container(border=True):
                    _c_g1, _c_g2 = st.columns([3, 1.5])
                    with _c_g1:
                        _g_coach_scelti = st.selectbox(
                            f"Giorni allenamento / settimana ({ath_plan})",
                            [1, 2, 3, 4, 5, 6, 7],
                            index=max(0, min(6, g_pl - 1)),
                            key=f"coach_giorni_sett_{ath_plan}",
                        )
                    with _c_g2:
                        st.write("")
                        if st.button("💾 Salva giorni", key=f"btn_coach_giorni_{ath_plan}", use_container_width=True):
                            df_dati, df_diario, df_profilo = aggiorna_giorni_atleta_coach(
                                ath_plan, _g_coach_scelti, df_utenti, df_dati, df_diario, df_profilo
                            )
                            st.success(f"Giorni per {ath_plan} impostati a {_g_coach_scelti}/sett.")
                            st.rerun()
                sess_opts_pl = [
                    s for s in opzioni_sessioni_da_giorni(g_pl) if s != "Sessione Personalizzata..."
                ] + ["Sessione Extra..."]

                st.markdown("#### 🥗 Imposta / Modifica Macro Alimentari")
                mac_att = df_macros[df_macros["Atleta"] == ath_plan]
                mac_on_2 = mac_att[mac_att["Tipo Giorno"].str.lower() == "giorno on"]
                mac_off_2 = mac_att[mac_att["Tipo Giorno"].str.lower() == "giorno off"]
                ha_on_off_2 = not mac_on_2.empty or not mac_off_2.empty
                m_last = mac_on_2.iloc[-1] if not mac_on_2.empty else (mac_att.iloc[-1] if not mac_att.empty else None)
                m_last_off = mac_off_2.iloc[-1] if not mac_off_2.empty else m_last

                mod_mac_2 = st.radio(
                    "Tipologia piano macro",
                    ["Macros unici", "Giorno ON e Giorno OFF"],
                    index=1 if ha_on_off_2 else 0,
                    horizontal=True,
                    key=f"rad_mac_2_{ath_plan}",
                )

                with st.form("form_coach_macros"):
                    m_ob = st.text_input(
                        "Obiettivo",
                        value=str(m_last["Obiettivo"]) if m_last is not None else "Ipertrofia / Ricomposizione",
                    )
                    if mod_mac_2 == "Giorno ON e Giorno OFF":
                        st.caption("⚡ Giorno ON")
                    mo1, mm1, mm2, mm3, mm4 = st.columns(5)
                    with mo1:
                        m_kcal = st.number_input("Calorie (kcal)", min_value=0, max_value=8000, step=25, value=int(m_last["Calorie (kcal)"]) if m_last is not None else 2500)
                    with mm1:
                        m_pro = st.number_input("Proteine (g)", min_value=0, max_value=600, step=5, value=int(m_last["Proteine (g)"]) if m_last is not None else 180)
                    with mm2:
                        m_cho = st.number_input("Carboidrati (g)", min_value=0, max_value=1200, step=5, value=int(m_last["Carboidrati (g)"]) if m_last is not None else 280)
                    with mm3:
                        m_fat = st.number_input("Grassi (g)", min_value=0, max_value=400, step=5, value=int(m_last["Grassi (g)"]) if m_last is not None else 70)
                    with mm4:
                        m_wat = st.number_input("Acqua (L)", min_value=0.0, max_value=15.0, step=0.5, value=float(m_last["Acqua (L)"]) if m_last is not None else 3.0)

                    if mod_mac_2 == "Giorno ON e Giorno OFF":
                        st.caption("🛌 Giorno OFF")
                        mo1_o, mm1_o, mm2_o, mm3_o, mm4_o = st.columns(5)
                        with mo1_o:
                            m_kcal_off = st.number_input("Calorie OFF (kcal)", min_value=0, max_value=8000, step=25, value=int(m_last_off["Calorie (kcal)"]) if m_last_off is not None else 2100)
                        with mm1_o:
                            m_pro_off = st.number_input("Proteine OFF (g)", min_value=0, max_value=600, step=5, value=int(m_last_off["Proteine (g)"]) if m_last_off is not None else 180)
                        with mm2_o:
                            m_cho_off = st.number_input("Carboidrati OFF (g)", min_value=0, max_value=1200, step=5, value=int(m_last_off["Carboidrati (g)"]) if m_last_off is not None else 200)
                        with mm3_o:
                            m_fat_off = st.number_input("Grassi OFF (g)", min_value=0, max_value=400, step=5, value=int(m_last_off["Grassi (g)"]) if m_last_off is not None else 70)
                        with mm4_o:
                            m_wat_off = st.number_input("Acqua OFF (L)", min_value=0.0, max_value=15.0, step=0.5, value=float(m_last_off["Acqua (L)"]) if m_last_off is not None else 3.0)

                    m_note = st.text_area(
                        "Note nutrizionali / indicazioni pasti",
                        value=str(m_last["Note Nutrizionali"]) if m_last is not None else "",
                        height=75,
                    )

                    if st.form_submit_button(
                        "💾 Salva Macro Alimentari", use_container_width=True
                    ):
                        oggi_s = str(datetime.date.today())
                        ob_s = m_ob.strip() or "Coaching"
                        if mod_mac_2 == "Giorno ON e Giorno OFF":
                            r_list = [
                                [ath_plan, "Giorno ON", ob_s, int(m_kcal), int(m_pro), int(m_cho), int(m_fat), float(m_wat), oggi_s, m_note.strip()],
                                [ath_plan, "Giorno OFF", ob_s, int(m_kcal_off), int(m_pro_off), int(m_cho_off), int(m_fat_off), float(m_wat_off), oggi_s, m_note.strip()],
                            ]
                        else:
                            r_list = [
                                [ath_plan, "Macros", ob_s, int(m_kcal), int(m_pro), int(m_cho), int(m_fat), float(m_wat), oggi_s, m_note.strip()],
                            ]
                        nuova_r_mac = pd.DataFrame(r_list, columns=COLONNE_MACROS)
                        df_macros = df_macros[df_macros["Atleta"] != ath_plan]
                        df_macros = pd.concat([df_macros, nuova_r_mac], ignore_index=True)
                        salva_csv_sicuro(df_macros, FILE_MACROS)
                        st.success(f"Macro alimentari salvati per {ath_plan}!")
                        st.rerun()


                st.divider()
                with st.expander("📤 Invio File, Foto & PDF agli Atleti", expanded=True):
                    opts = [u for u in df_utenti["Username"].tolist() if str(u).strip()] if "Username" in df_utenti.columns else [ath_plan]
                    dests = st.multiselect("Seleziona atleti destinatari", options=opts or [ath_plan], default=[ath_plan] if ath_plan in (opts or [ath_plan]) else [], key=f"dest_fc_{ath_plan}")
                    foto_up = st.file_uploader("Seleziona PDF, foto o altri file", type=None, accept_multiple_files=True, key=f"up_fc_{ath_plan}")
                    nota = st.text_input("Nota / etichetta opzionale", key=f"note_fc_{ath_plan}")
                    if foto_up and dests and st.button(f"📤 Invia {len(foto_up)} file", key=f"btn_fc_{ath_plan}", use_container_width=True):
                        tag = "".join(c if c.isalnum() or c in "_-" else "_" for c in nota.strip()).strip("_")
                        for da in dests:
                            d_dir = Path("file_coach") / str(da).strip().lower()
                            d_dir.mkdir(parents=True, exist_ok=True)
                            for i, fo in enumerate(foto_up, 1):
                                ext = Path(fo.name).suffix.lower() or ".bin"
                                base = f"{datetime.date.today().isoformat()}_{tag}_{i}" if tag else f"{datetime.date.today().isoformat()}_{i}_{Path(fo.name).stem}"
                                (d_dir / ("".join(c if c.isalnum() or c in "_-" else "_" for c in base) + ext)).write_bytes(fo.getvalue())
                        st.success("File inviati!"); st.rerun()
                    ath_key = str(ath_plan).strip().lower()
                    c_dir = Path("file_coach") / ath_key
                    c_dir.mkdir(parents=True, exist_ok=True)
                    files_a = sorted([f for f in c_dir.iterdir() if f.is_file()], key=lambda x: x.stat().st_mtime, reverse=True)
                    for fp in files_a:
                        c1, c2 = st.columns([4, 1])
                        with c1:
                            if fp.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}:
                                st.image(str(fp), caption=fp.name, use_container_width=True)
                            else:
                                st.download_button(f"⬇️ {fp.name}", fp.read_bytes(), file_name=fp.name, key=f"dlc_{ath_key}_{fp.name}")
                        with c2:
                            if st.button("🗑️", key=f"delc_{ath_key}_{fp.stat().st_ino}_{fp.name}", use_container_width=True):
                                ok, msg = _elimina_file_sicuro(fp)
                                if ok:
                                    st.rerun()
                                else:
                                    st.error(msg)
                    ricevuti = []
                    base_fc = Path("file_coach")
                    if base_fc.exists():
                        for sub in base_fc.iterdir():
                            if sub.is_dir() and sub.name.strip().lower() == ath_key:
                                in_d = sub / "da_atleta"
                                if in_d.exists() and in_d.is_dir():
                                    ricevuti.extend([f for f in in_d.iterdir() if f.is_file()])
                    ricevuti = sorted(ricevuti, key=lambda x: x.stat().st_mtime, reverse=True)
                    _drv_sing = _rp_elenco_file_drive(ath_key)
                    if ricevuti or _drv_sing:
                        st.markdown(f"**📩 Ricevuti dall'atleta ({len(ricevuti) + len(_drv_sing)}):**")
                        for fi in ricevuti:
                            ra1, ra2 = st.columns([4, 1])
                            with ra1:
                                if fi.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}:
                                    st.image(str(fi), caption=fi.name, use_container_width=True)
                                else:
                                    st.markdown(f"📄 **{fi.name}**")
                                    st.download_button(f"⬇️ Scarica {fi.name}", fi.read_bytes(), file_name=fi.name, key=f"dlin_{ath_key}_{fi.name}")
                            with ra2:
                                if st.button("🗑️", key=f"delin_{ath_key}_{fi.stat().st_ino}_{fi.name}", use_container_width=True):
                                    ok, msg = _elimina_file_sicuro(fi)
                                    if ok:
                                        st.rerun()
                                    else:
                                        st.error(msg)
                    if _drv_sing:
                        st.markdown("**☁️ Su Google Drive:**")
                        for _idx_ds, _di_s in enumerate(_drv_sing):
                            _ds1, _ds2 = st.columns([4, 1.2])
                            with _ds1:
                                _dt_s = f" · {str(_di_s.get('created', ''))[:10]}" if _di_s.get("created") else ""
                                st.markdown(f"`{_di_s.get('name', 'file')}`{_dt_s}")
                            with _ds2:
                                if _di_s.get("url"):
                                    st.link_button("🔗 Apri", _di_s["url"], use_container_width=True, key=f"drv_sing_{ath_key}_{_idx_ds}")
                    if not ricevuti and not _drv_sing:
                        st.caption(f"Nessun file ricevuto da {ath_plan}.")
                st.divider()
                st.markdown(f"##### ✏️ Scheda completa modificabile di **{ath_plan}**")
                _ath_key = str(ath_plan).strip().lower()
                _mask_ath = df_scheda["Atleta"].astype(str).str.strip().str.lower() == _ath_key
                _df_ath = df_scheda[_mask_ath].copy()
                if _df_ath.empty:
                    st.info(f"Nessun esercizio caricato ancora per **{ath_plan}**. Compila il modulo qui sotto per iniziare.")
                else:
                    _df_ath_ed = _df_ath.copy()
                    _df_ath_ed["_ord_num"] = pd.to_numeric(_df_ath_ed["Ordine"], errors="coerce").fillna(999)
                    _df_ath_ed = _df_ath_ed.sort_values(by=["Sessione", "_ord_num", "Esercizio"], kind="mergesort")
                    _sessioni_ath_ed = [
                        str(s).strip()
                        for s in _df_ath_ed["Sessione"].dropna().unique()
                        if str(s).strip()
                    ]
                    st.caption(
                        f"**{len(_df_ath_ed)} esercizi** su **{len(_sessioni_ath_ed)} sessioni** — "
                        "le celle restano in bozza finché non premi **Salva tutte le modifiche scheda**."
                    )
                    _btn_top_col1, _btn_top_col2 = st.columns([3, 1])
                    with _btn_top_col1:
                        _save_top_clicked = st.button(
                            f"💾 Salva tutte le modifiche scheda di {ath_plan}",
                            type="primary",
                            use_container_width=True,
                            key=f"btn_save_top_scheda_{_ath_key}",
                        )
                    with _btn_top_col2:
                        if st.button(
                            "↩️ Annulla",
                            use_container_width=True,
                            key=f"btn_reset_scheda_{_ath_key}",
                        ):
                            for _k_ed in [k for k in list(st.session_state.keys()) if str(k).startswith(f"full_ed_{_ath_key}_")]:
                                st.session_state.pop(_k_ed, None)
                            st.rerun()

                    _cols_scheda_ed = [
                        c for c in ["Ordine", "Esercizio", "Serie Target", "Ripetizioni Target", "RPE / Recupero", "Note Scheda"]
                        if c in _df_ath_ed.columns
                    ]
                    _edited_by_sess = {}

                    for _idx_s, _s_nome in enumerate(_sessioni_ath_ed):
                        _sub_ed = _df_ath_ed[_df_ath_ed["Sessione"].astype(str).str.strip() == _s_nome][_cols_scheda_ed].copy()
                        _sub_ed["Ordine"] = pd.to_numeric(_sub_ed["Ordine"], errors="coerce").fillna(1).astype(int)
                        for _c_s in ["Esercizio", "Serie Target", "Ripetizioni Target", "RPE / Recupero", "Note Scheda"]:
                            if _c_s in _sub_ed.columns:
                                _sub_ed[_c_s] = _sub_ed[_c_s].fillna("").astype(str)

                        with st.expander(f"🗓️ {_s_nome} ({len(_sub_ed)} esercizi)", expanded=(_idx_s == 0)):
                            _edited_by_sess[_s_nome] = st.data_editor(
                                _sub_ed,
                                num_rows="dynamic",
                                use_container_width=True,
                                hide_index=True,
                                column_config={
                                    "Ordine": st.column_config.NumberColumn("Ordine", min_value=1, max_value=99, step=1),
                                    "Esercizio": st.column_config.TextColumn("Esercizio", required=True),
                                    "Serie Target": st.column_config.TextColumn("Serie Target"),
                                    "Ripetizioni Target": st.column_config.TextColumn("Ripetizioni Target"),
                                    "RPE / Recupero": st.column_config.TextColumn("RPE / Recupero"),
                                    "Note Scheda": st.column_config.TextColumn("Note Scheda"),
                                },
                                key=f"full_ed_{_ath_key}_{_idx_s}_{_s_nome}",
                            )

                    _save_bot_clicked = st.button(
                        f"💾 Salva tutte le modifiche scheda di {ath_plan}",
                        type="primary",
                        use_container_width=True,
                        key=f"btn_save_full_scheda_{_ath_key}",
                    )
                    if _save_top_clicked or _save_bot_clicked:
                        _righe_nuove_ath = []
                        for _s_nome, _df_ed_out in _edited_by_sess.items():
                            for _, _rw in _df_ed_out.iterrows():
                                _es_nome = str(_rw.get("Esercizio", "")).strip()
                                if not _es_nome:
                                    continue
                                _righe_nuove_ath.append({
                                    "Atleta": _ath_key,
                                    "Sessione": _s_nome,
                                    "Ordine": _safe_int(_rw.get("Ordine", 1), 1),
                                    "Esercizio": _es_nome,
                                    "Serie Target": str(_rw.get("Serie Target", "")).strip(),
                                    "Ripetizioni Target": str(_rw.get("Ripetizioni Target", "")).strip(),
                                    "RPE / Recupero": str(_rw.get("RPE / Recupero", "")).strip(),
                                    "Note Scheda": str(_rw.get("Note Scheda", "")).strip(),
                                })

                        _df_altri_ath = df_scheda[~_mask_ath].copy()
                        _df_ath_agg = (
                            pd.DataFrame(_righe_nuove_ath, columns=COLONNE_SCHEDA)
                            if _righe_nuove_ath
                            else pd.DataFrame(columns=COLONNE_SCHEDA)
                        )
                        df_scheda = pd.concat([_df_altri_ath, _df_ath_agg], ignore_index=True)
                        salva_csv_sicuro(df_scheda, FILE_SCHEDA)
                        if hasattr(st, "cache_data"):
                            st.cache_data.clear()
                        from datetime import datetime as _dt_save_cls
                        st.session_state['last_scheda_save_msg'] = f"✅ Salvata scheda di **{ath_plan}** ({len(_righe_nuove_ath)} esercizi) alle {_dt_save_cls.now().strftime('%H:%M:%S')}."
                        st.success(st.session_state['last_scheda_save_msg'])
                        st.rerun()

                with st.expander("🌐 Vedi schede di tutti gli atleti", expanded=False):
                    if df_scheda.empty:
                        st.info("Non ci sono schede salvate.")
                    else:
                        _df_all = df_scheda.copy()
                        _df_all["_ord_num"] = pd.to_numeric(_df_all["Ordine"], errors="coerce").fillna(999)
                        _df_all = _df_all.sort_values(by=["Atleta", "Sessione", "_ord_num", "Esercizio"], kind="mergesort")
                        for _a_nome in [str(a).strip() for a in _df_all["Atleta"].dropna().unique() if str(a).strip()]:
                            _sub_a = _df_all[_df_all["Atleta"].astype(str).str.strip() == _a_nome]
                            _cols_a = [
                                c for c in ["Sessione", "Ordine", "Esercizio", "Serie Target", "Ripetizioni Target", "RPE / Recupero", "Note Scheda"]
                                if c in _sub_a.columns
                            ]
                            st.markdown(f"**{_a_nome}** — {len(_sub_a)} esercizi")
                            st.dataframe(_sub_a[_cols_a], use_container_width=True, hide_index=True)

                st.divider()

                # Selezione sessione attiva per compilare e modificare
                _sess_esistenti = [
                    str(s).strip()
                    for s in _df_ath.get("Sessione", pd.Series(dtype=str)).dropna().unique()
                    if str(s).strip()
                ] if not _df_ath.empty else []
                _base_sess = list(globals().get("sess_opts_pl") or globals().get("opzioni_sessioni") or ["Giorno 1", "Giorno 2", "Giorno 3", "Giorno 4", "Giorno 5", "Giorno 6"])
                _sess_opzioni = list(dict.fromkeys(_base_sess + _sess_esistenti + ["Nuova sessione..."]))

                st.markdown(
                    f'<div style="background:rgba(217,35,68,0.14);border-left:4px solid #ff3b5c;padding:8px 12px;border-radius:6px;margin-bottom:8px;">\U0001f3cb\ufe0f Programmazione di <strong>{ath_plan}</strong></div>',
                    unsafe_allow_html=True,
                )
                _sc_col1, _sc_col2 = st.columns([2, 1])
                with _sc_col1:
                    _sess_scelta = st.selectbox(
                        "Sessione su cui lavorare",
                        _sess_opzioni,
                        key=f"coach_sess_work_{_ath_key}",
                    )
                with _sc_col2:
                    if _sess_scelta == "Nuova sessione...":
                        _sess_attiva = st.text_input(
                            "Nome nuova sessione",
                            value=f"Giorno {_safe_int(len(_sess_esistenti) + 1, 1)}",
                            key=f"coach_sess_new_name_{_ath_key}",
                        ).strip()
                    else:
                        _sess_attiva = str(_sess_scelta).strip()

                _df_sess_attiva = (
                    _df_ath[_df_ath["Sessione"].astype(str).str.strip() == _sess_attiva].copy()
                    if (not _df_ath.empty and _sess_attiva)
                    else pd.DataFrame(columns=COLONNE_SCHEDA)
                )
                if not _df_sess_attiva.empty:
                    _df_sess_attiva["_ord_num"] = pd.to_numeric(_df_sess_attiva["Ordine"], errors="coerce").fillna(999)
                    _df_sess_attiva = _df_sess_attiva.sort_values(by=["_ord_num", "Esercizio"], kind="mergesort")

                _ord_prossimo = (
                    _safe_int(pd.to_numeric(_df_sess_attiva["Ordine"], errors="coerce").max(), 0) + 1
                    if not _df_sess_attiva.empty
                    else 1
                )

                # --- 2. COMPILARE: AGGIUNGI ESERCIZIO ---
                st.markdown(f"##### ➕ Aggiungi esercizio a **{_sess_attiva or 'Sessione'}** — *{ath_plan}*")
                _cat_es = list(globals().get("LISTA_ESERCIZI_ESTESA") or [])
                _opts_es = ["— Scrivi a mano —"] + _cat_es

                with st.form(f"form_add_sc_facile_{_ath_key}", clear_on_submit=True):
                    _f1, _f2 = st.columns([2.2, 1.3])
                    with _f1:
                        _es_sel = st.selectbox("Esercizio da elenco", _opts_es, key=f"add_es_sel_{_ath_key}")
                    with _f2:
                        _es_txt = st.text_input("Oppure scrivi nome esercizio", value="", key=f"add_es_txt_{_ath_key}")

                    _g1, _g2, _g3, _g4 = st.columns([0.8, 1.0, 1.2, 1.5])
                    with _g1:
                        _ord_in = st.number_input("Ordine", min_value=1, max_value=99, value=max(1, _ord_prossimo), step=1)
                    with _g2:
                        _ser_in = st.text_input("Serie Target", value="3")
                    with _g3:
                        _rep_in = st.text_input("Ripetizioni Target", value="8-10")
                    with _g4:
                        _rpe_in = st.text_input("RPE / Recupero", value="RPE 8 · 2'")

                    _note_in = st.text_input("Note (esecuzione, fermo, progressione)", value="")

                    if st.form_submit_button("➕ Aggiungi alla scheda", type="primary", use_container_width=True):
                        _es_finale = _es_txt.strip() if _es_txt.strip() else ("" if _es_sel == "— Scrivi a mano —" else str(_es_sel).strip())
                        if not _sess_attiva:
                            st.warning("Inserisci il nome della sessione.")
                        elif not _es_finale:
                            st.warning("Scegli un esercizio dall'elenco oppure scrivilo.")
                        else:
                            _nuova_r = pd.DataFrame(
                                [{
                                    "Atleta": _ath_key,
                                    "Sessione": _sess_attiva,
                                    "Ordine": _safe_int(_ord_in, 1),
                                    "Esercizio": _es_finale,
                                    "Serie Target": _ser_in.strip(),
                                    "Ripetizioni Target": _rep_in.strip(),
                                    "RPE / Recupero": _rpe_in.strip(),
                                    "Note Scheda": _note_in.strip(),
                                }],
                                columns=COLONNE_SCHEDA,
                            )
                            df_scheda = pd.concat([df_scheda, _nuova_r], ignore_index=True)
                            salva_csv_sicuro(df_scheda, FILE_SCHEDA)
                            st.success(f"Aggiunto '{_es_finale}' in '{_sess_attiva}' per {ath_plan}.")
                            st.rerun()

                # --- 3. MODIFICARE: TABELLA DIRETTA DELLA SESSIONE ---
                st.markdown(f"##### ✏️ Modifica esercizi di **{_sess_attiva or 'Sessione'}**")
                if _df_sess_attiva.empty:
                    st.caption("Nessun esercizio in questa sessione da modificare.")
                else:
                    _cols_ed = ["Ordine", "Esercizio", "Serie Target", "Ripetizioni Target", "RPE / Recupero", "Note Scheda"]
                    _ed_df = _df_sess_attiva[_cols_ed].copy()
                    _ed_df["Ordine"] = pd.to_numeric(_ed_df["Ordine"], errors="coerce").fillna(1).astype(int)
                    for _c in ["Esercizio", "Serie Target", "Ripetizioni Target", "RPE / Recupero", "Note Scheda"]:
                        _ed_df[_c] = _ed_df[_c].fillna("").astype(str)

                    _ed_ris = st.data_editor(
                        _ed_df,
                        num_rows="dynamic",
                        use_container_width=True,
                        hide_index=True,
                        column_config={
                            "Ordine": st.column_config.NumberColumn("Ordine", min_value=1, max_value=99, step=1),
                            "Esercizio": st.column_config.TextColumn("Esercizio", required=True),
                            "Serie Target": st.column_config.TextColumn("Serie Target"),
                            "Ripetizioni Target": st.column_config.TextColumn("Ripetizioni Target"),
                            "RPE / Recupero": st.column_config.TextColumn("RPE / Recupero"),
                            "Note Scheda": st.column_config.TextColumn("Note Scheda"),
                        },
                        key=f"de_scheda_{_ath_key}_{_sess_attiva}",
                    )

                    if st.button("💾 Salva modifiche sessione", type="primary", use_container_width=True, key=f"btn_save_de_{_ath_key}_{_sess_attiva}"):
                        _righe_agg = []
                        for _, _rw in _ed_ris.iterrows():
                            _nm = str(_rw.get("Esercizio", "")).strip()
                            if not _nm:
                                continue
                            _righe_agg.append({
                                "Atleta": _ath_key,
                                "Sessione": _sess_attiva,
                                "Ordine": _safe_int(_rw.get("Ordine", 1), 1),
                                "Esercizio": _nm,
                                "Serie Target": str(_rw.get("Serie Target", "")).strip(),
                                "Ripetizioni Target": str(_rw.get("Ripetizioni Target", "")).strip(),
                                "RPE / Recupero": str(_rw.get("RPE / Recupero", "")).strip(),
                                "Note Scheda": str(_rw.get("Note Scheda", "")).strip(),
                            })
                        _m_s_cur = (
                            (df_scheda["Atleta"].astype(str).str.strip().str.lower() == _ath_key)
                            & (df_scheda["Sessione"].astype(str).str.strip() == _sess_attiva)
                        )
                        _altre_righe = df_scheda[~_m_s_cur].copy()
                        _sost_righe = pd.DataFrame(_righe_agg, columns=COLONNE_SCHEDA) if _righe_agg else pd.DataFrame(columns=COLONNE_SCHEDA)
                        df_scheda = pd.concat([_altre_righe, _sost_righe], ignore_index=True)
                        salva_csv_sicuro(df_scheda, FILE_SCHEDA)
                        st.success(f"Salvata '{_sess_attiva}' ({len(_righe_agg)} esercizi).")
                        st.rerun()

                # --- COPIA / PULIZIA ---
                with st.expander("📋 Copia sessione o scheda · Elimina o svuota", expanded=False):
                    _lista_dest = sorted({
                        str(a).strip().lower()
                        for a in df_utenti.get("Atleta", pd.Series(dtype=str)).dropna()
                        if str(a).strip() and str(a).strip().lower() != "coach"
                    }) or [_ath_key]
                    _cp_l, _cp_r = st.columns(2)
                    with _cp_l:
                        _dest_ath = st.selectbox("Atleta di destinazione", _lista_dest, key=f"dest_ath_sc_{_ath_key}")
                        _dest_sess = st.text_input("Nome sessione copiata", value=_sess_attiva, key=f"dest_sess_sc_{_ath_key}")
                    with _cp_r:
                        if st.button("📄 Copia questa sessione", use_container_width=True, key=f"cp_one_sess_{_ath_key}"):
                            if _df_sess_attiva.empty:
                                st.warning("La sessione selezionata non ha esercizi.")
                            elif not _dest_sess.strip():
                                st.warning("Inserisci il nome della sessione di destinazione.")
                            else:
                                _c_s = _df_sess_attiva[COLONNE_SCHEDA].copy()
                                _c_s["Atleta"] = _dest_ath.strip().lower()
                                _c_s["Sessione"] = _dest_sess.strip()
                                df_scheda = pd.concat([df_scheda, _c_s], ignore_index=True)
                                salva_csv_sicuro(df_scheda, FILE_SCHEDA)
                                st.success(f"Sessione copiata su {_dest_ath} ({_dest_sess.strip()}).")
                                st.rerun()
                        if st.button("📚 Copia tutta la scheda atleta", use_container_width=True, key=f"cp_all_sc_{_ath_key}"):
                            if _df_ath.empty:
                                st.warning("L'atleta non ha esercizi in scheda.")
                            else:
                                _c_a = _df_ath[COLONNE_SCHEDA].copy()
                                _c_a["Atleta"] = _dest_ath.strip().lower()
                                df_scheda = pd.concat([df_scheda, _c_a], ignore_index=True)
                                salva_csv_sicuro(df_scheda, FILE_SCHEDA)
                                st.success(f"Scheda completa copiata su {_dest_ath}.")
                                st.rerun()

                    st.divider()
                    if _sess_esistenti:
                        _dl1, _dl2 = st.columns([2, 1])
                        with _dl1:
                            _s_del = st.selectbox("Sessione da eliminare", _sess_esistenti, key=f"sel_del_s_{_ath_key}")
                        with _dl2:
                            if st.button("🗑️ Elimina sessione", use_container_width=True, key=f"btn_del_s_{_ath_key}"):
                                _m_del = (
                                    (df_scheda["Atleta"].astype(str).str.strip().str.lower() == _ath_key)
                                    & (df_scheda["Sessione"].astype(str).str.strip() == _s_del)
                                )
                                df_scheda = df_scheda[~_m_del].reset_index(drop=True)
                                salva_csv_sicuro(df_scheda, FILE_SCHEDA)
                                st.success(f"Sessione '{_s_del}' eliminata.")
                                st.rerun()

                    _conf_sv = st.checkbox(f"Confermo di voler svuotare tutta la scheda di {ath_plan}", key=f"conf_sv_{_ath_key}")
                    if st.button(f"⚠️ Svuota tutta la scheda di {ath_plan}", use_container_width=True, key=f"btn_sv_{_ath_key}"):
                        if not _conf_sv:
                            st.warning("Spunta prima la conferma.")
                        else:
                            df_scheda = df_scheda[~_mask_ath].reset_index(drop=True)
                            salva_csv_sicuro(df_scheda, FILE_SCHEDA)
                            st.success(f"Scheda completa di {ath_plan} svuotata.")
                            st.rerun()

        # --- TAB COACH 3: FEEDBACK & BENESSERE ---
    elif _idx_c == 2:
            if not df_diario.empty:
                diario_coach = df_diario.copy()
                if "filtro_atleta" in locals() and filtro_atleta != "Tutti gli atleti":
                    diario_coach = diario_coach[diario_coach["Atleta"] == filtro_atleta]
                if "filtro_sett" in locals() and filtro_sett != "Tutte le settimane":
                    diario_coach = diario_coach[diario_coach["Settimana"] == filtro_sett]
                if "filtro_sess" in locals() and filtro_sess != "Tutte le sessioni":
                    diario_coach = diario_coach[diario_coach["Sessione"] == filtro_sess]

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

                st.dataframe(
                    diario_coach.sort_values(by="Data", ascending=False),
                    use_container_width=True,
                    hide_index=True,
                )
            else:
                st.info("Nessun feedback di sessione inviato finora.")

            st.divider()
            if not df_profilo.empty:
                prof_coach = df_profilo.copy()
                if "filtro_atleta" in locals() and filtro_atleta != "Tutti gli atleti":
                    prof_coach = prof_coach[prof_coach["Atleta"] == filtro_atleta]
                if "filtro_sett" in locals() and filtro_sett != "Tutte le settimane":
                    prof_coach = prof_coach[prof_coach["Settimana"] == filtro_sett]
                st.markdown("**Check peso, appetito e digestione:**")
                st.dataframe(
                    prof_coach.sort_values(by="Data", ascending=False),
                    use_container_width=True,
                    hide_index=True,
                )
            else:
                st.info("Nessun check fisico o digestivo registrato finora.")

        # --- TAB COACH 4: APPROVAZIONI, RINNOVI & ESPULSIONE ---
    elif _idx_c == 3:
        st.markdown("#### Approvazione manuale ragazzi registrati")
        in_attesa = df_utenti[
            (~df_utenti["Username"].isin(COACH_USERS))
            & (df_utenti["Stato"].str.lower() == "in attesa")
        ]
        if not in_attesa.empty:
            for _, r_att in in_attesa.iterrows():
                u_att = r_att["Username"]
                a_col1, a_col2, a_col3 = st.columns([3, 1.2, 1.2])
                with a_col1:
                    st.markdown(
                        f"**{u_att}** · {r_att['GiorniSettimana']} giorni/sett · Stato: `In attesa`"
                    )
                with a_col2:
                    if st.button("✅ Approva", key=f"app_{u_att}", use_container_width=True):
                        df_utenti.loc[
                            df_utenti["Username"] == u_att, "Stato"
                        ] = "Attivo"
                        salva_csv_sicuro(df_utenti, FILE_UTENTI)
                        st.success(f"Atleta '{u_att}' approvato e attivato.")
                        st.rerun()
                with a_col3:
                    if st.button("❌ Rifiuta", key=f"rif_{u_att}", use_container_width=True):
                        df_utenti = df_utenti[
                            df_utenti["Username"] != u_att
                        ].reset_index(drop=True)
                        salva_csv_sicuro(df_utenti, FILE_UTENTI)
                        st.success(f"Richiesta di '{u_att}' rifiutata e rimossa.")
                        st.rerun()
            st.divider()
        else:
            st.caption("Nessuna richiesta di iscrizione in attesa al momento.")

        st.markdown("#### Gestione rinnovi, sospensione e rimozione atleti")
        st.caption(
            "Se un atleta non rinnova, impostalo su **Sospeso** per bloccarne l'accesso o **Elimina account** per rimuoverlo."
        )

        atleti_gestibili = df_utenti[~df_utenti["Username"].isin(COACH_USERS)].copy()

        if not atleti_gestibili.empty:
            st.dataframe(
                atleti_gestibili[
                    ["Username", "Stato", "Scadenza", "GiorniSettimana"]
                ],
                use_container_width=True,
                hide_index=True,
            )

            with st.container(border=True):
                _ga_sel = st.selectbox("Giorni allenamento / settimana (modifica rapida)", sorted(atleti_gestibili["Username"].unique().tolist()), key="coach_ga_sel_giorni")
                _ga_row = atleti_gestibili[atleti_gestibili["Username"] == _ga_sel]
                _ga_cur = _safe_int(_ga_row.iloc[0]["GiorniSettimana"], 0) if not _ga_row.empty else 4
                _c_ga1, _c_ga2 = st.columns([3, 1.5])
                with _c_ga1:
                    _ga_new_g = st.selectbox("Nuovo numero giorni/sett", [1, 2, 3, 4, 5, 6, 7], index=max(0, min(6, _ga_cur - 1)), key="coach_ga_new_giorni")
                with _c_ga2:
                    st.write("")
                    if st.button("💾 Aggiorna giorni", key="btn_coach_ga_giorni", use_container_width=True):
                        df_dati, df_diario, df_profilo = aggiorna_giorni_atleta_coach(_ga_sel, _ga_new_g, df_utenti, df_dati, df_diario, df_profilo)
                        st.success(f"Aggiornati a {_ga_new_g} giorni/sett per {_ga_sel}.")
                        st.rerun()
            with st.form("form_gestione_rinnovo"):
                ga1, ga2, ga3 = st.columns([2, 1.5, 1.5])
                with ga1:
                    target_atleta = st.selectbox(
                        "Seleziona atleta",
                        sorted(atleti_gestibili["Username"].unique().tolist()),
                    )
                with ga2:
                    nuovo_stato = st.selectbox(
                        "Stato accesso",
                        ["Attivo", "Sospeso (Non rinnovato)", "In attesa"],
                    )
                with ga3:
                    scadenza_input = st.text_input(
                        "Data scadenza (AAAA-MM-GG)",
                        placeholder="es. 2026-12-31",
                    )

                azione_scelta = st.radio(
                    "Azione",
                    ["Aggiorna stato / scadenza", "Elimina account definitivamente"],
                    horizontal=True,
                )

                if st.form_submit_button("Applica modifica", use_container_width=True):
                    if azione_scelta == "Elimina account definitivamente":
                        df_utenti = df_utenti[
                            df_utenti["Username"] != target_atleta
                        ].reset_index(drop=True)
                        salva_csv_sicuro(df_utenti, FILE_UTENTI)
                        st.success(f"Account di '{target_atleta}' eliminato.")
                        st.rerun()
                    else:
                        if nuovo_stato.startswith("Sospeso"):
                            stato_salvato = "Sospeso"
                        elif nuovo_stato == "In attesa":
                            stato_salvato = "In attesa"
                        else:
                            stato_salvato = "Attivo"

                        idx_ut = df_utenti[
                            df_utenti["Username"] == target_atleta
                        ].index
                        df_utenti.loc[idx_ut, "Stato"] = stato_salvato
                        if scadenza_input.strip():
                            df_utenti.loc[idx_ut, "Scadenza"] = scadenza_input.strip()
                        salva_csv_sicuro(df_utenti, FILE_UTENTI)
                        st.success(
                            f"Aggiornato '{target_atleta}': stato = {stato_salvato}."
                        )
                        st.rerun()
        else:
            st.info("Non ci sono account atleta registrati al momento.")
    st.divider()
    st.markdown("### 💬 Chat Privata con gli Atleti")
    if not tutti_atleti_coach:
        st.info("Nessun atleta registrato con cui chattare.")
    else:
        # Ordina mettendo prima gli atleti il cui ultimo messaggio è dell'atleta
        def _ha_risposta_atleta(ath_name: str) -> bool:
            s_m = df_chat[df_chat["Atleta"] == ath_name]
            if s_m.empty:
                return False
            return str(s_m.iloc[-1]["Ruolo"]).strip().lower() != "coach"

        atleti_ordinati_chat = sorted(
            tutti_atleti_coach,
            key=lambda a: (0 if _ha_risposta_atleta(a) else 1, a),
        )
        pendenti_chat = [a for a in atleti_ordinati_chat if _ha_risposta_atleta(a)]
        if pendenti_chat:
            st.info(
                "✉️ Ultimo messaggio da leggere/rispondere dall'atleta: "
                + ", ".join([f"**{a.capitalize()}**" for a in pendenti_chat])
            )

        ath_chat_sel = st.selectbox(
            "Seleziona chat privata atleta",
            atleti_ordinati_chat,
            format_func=lambda a: f"{'✉️ ' if _ha_risposta_atleta(a) else '💬 '}{a.capitalize()}",
            key="sel_ath_chat_coach",
        )

        df_chat = render_thread_chat(
            df_chat,
            ath_chat_sel,
            chiave_prefisso=f"coach_chat_{ath_chat_sel}",
            consenti_elimina=True,
        )

        with st.form(f"form_chat_coach_{ath_chat_sel}", clear_on_submit=True):
            msg_coach_in = st.text_area(
                f"Rispondi in privato a {ath_chat_sel.capitalize()}",
                height=80,
                placeholder="Scrivi qui indicazioni su scheda, carichi, alimentazione o recupero...",
            )
            if st.form_submit_button("📤 Invia messaggio privato", use_container_width=True):
                if msg_coach_in.strip():
                    now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
                    nuova_m = pd.DataFrame(
                        [
                            [
                                now_str,
                                ath_chat_sel,
                                str(st.session_state.utente_loggato),
                                "coach",
                                msg_coach_in.strip(),
                            ]
                        ],
                        columns=COLONNE_CHAT,
                    )
                    df_chat = pd.concat([df_chat, nuova_m], ignore_index=True)
                    salva_csv_sicuro(df_chat, FILE_CHAT)
                    st.rerun()
                else:
                    st.warning("Scrivi un messaggio prima di inviare.")

    render_box_vitastrong()

# --- AREA PERSONALE DELL'ATLETA ---
else:
    atleta = st.session_state.utente_loggato
    riga_ut = df_utenti[df_utenti["Username"] == atleta]
    giorni_sett_attuale = (
        int(riga_ut.iloc[0]["GiorniSettimana"]) if not riga_ut.empty else 4)

    col_titolo, col_out = st.columns([5, 1])
    with col_titolo:
        st.markdown("""
<style>
/* WF_UI_POLISH_V1 */
.block-container {
    padding-top: 1.15rem !important;
    padding-bottom: 2.2rem !important;
    max-width: 920px;
}
div[data-testid=\"stExpander\"] {
    border-radius: 12px !important;
    border: 1px solid rgba(255, 255, 255, 0.09) !important;
    margin-bottom: 0.45rem !important;
    overflow: hidden;
}
div[data-testid=\"stExpander\"] summary {
    font-weight: 600 !important;
    padding-top: 0.55rem !important;
    padding-bottom: 0.55rem !important;
}
button[data-baseweb=\"tab\"] {
    font-weight: 600 !important;
    border-radius: 8px 8px 0 0 !important;
}
.stButton > button, .stFormSubmitButton > button {
    border-radius: 10px !important;
    font-weight: 600 !important;
    min-height: 2.55rem !important;
}
</style>
""", unsafe_allow_html=True)
        st.subheader(f"🏋️ Area Atleta — {atleta.capitalize()}")
    with col_out:
        if st.button("Esci", use_container_width=True):
            pulisci_sessione_persistente()
            st.rerun()


    _ath_dir_chiuso = Path("file_coach") / str(atleta).strip().lower()
    _img_ext_c = {".png", ".jpg", ".jpeg", ".webp"}
    _doc_ext_c = {".pdf", ".txt", ".csv", ".doc", ".docx", ".xls", ".xlsx"}
    _file_coach_ath = (
        sorted(
            [
                f for f in _ath_dir_chiuso.iterdir()
                if f.is_file() and f.suffix.lower() in (_img_ext_c | _doc_ext_c)
            ],
            key=lambda x: x.stat().st_mtime,
            reverse=True,
        )
        if _ath_dir_chiuso.exists() and _ath_dir_chiuso.is_dir()
        else [],
    )
    if _file_coach_ath:
        _r_u_atleta = df_utenti[
            df_utenti["Username"].astype(str).str.strip().str.lower() == str(atleta).strip().lower()
        ]
        if not _r_u_atleta.empty:
            _barra_scadenza_abbonamento(
                _r_u_atleta.iloc[0].get("ScadenzaAbbonamento", ""),
                _r_u_atleta.iloc[0].get("NotaScadenza", ""),
                per_coach=False,
            )
    if st.button("🔄 Aggiorna dati", key="btn_refresh_atleta", use_container_width=True):
        forza_refresh_dati()
    if "df_scheda" in locals() and isinstance(df_scheda, pd.DataFrame) and not df_scheda.empty:
        _sc_top = df_scheda[df_scheda["Atleta"].astype(str).str.strip().str.lower() == str(atleta).strip().lower()].copy()
        if not _sc_top.empty:
            _sess_top = sorted(
                [x for x in _sc_top["Sessione"].dropna().astype(str).str.strip().unique() if x]
            )
            with st.expander(f"📋 Scheda atleta ({len(_sess_top)} sedute)", expanded=False):
                if _sess_top:
                    _sel_top = st.selectbox(
                        "Seduta assegnata",
                        _sess_top,
                        key=f"top_scheda_sess_{atleta}",
                    )
                    _righe_top = _sc_top[_sc_top["Sessione"].astype(str).str.strip() == _sel_top]
                    _dt_top_rif = str(datetime.date.today())
                    st.session_state["_wf_topser_seq"] = 0
                    for _, _rt in _righe_top.iterrows():
                        _st_s = str(_rt.get("Serie Target", "")).strip()
                        _st_r = str(_rt.get("Ripetizioni Target", "")).strip()
                        _st_c = str(_rt.get("RPE / Recupero", "")).strip()
                        _st_nt = str(_rt.get("Note Scheda", "")).strip()
                        _st_det = " · ".join(
                            [p_i for p_i in [f"{_st_s} serie" if _st_s else "", f"{_st_r} rip" if _st_r else "", f"Rec: {_st_c}" if _st_c else ""] if p_i]
                        )
                        _es_top_nome = str(_rt.get("Esercizio", "")).strip()
                        st.markdown(
                            f"- **{_es_top_nome}**"
                            + (f" — `{_st_det}`" if _st_det else "")
                        )
                        if _st_nt:
                            st.caption(f"  📝 Note coach: {_st_nt}")

                        if isinstance(df_dati, pd.DataFrame) and not df_dati.empty and _es_top_nome:
                            _ath_r_k = str(atleta).strip().lower()
                            _mask_riep = (
                                (df_dati["Atleta"].astype(str).str.strip().str.lower() == _ath_r_k)
                                & (df_dati["Data"].astype(str).str.strip().str.slice(0, 10) == str(_dt_top_rif)[:10])
                                & (df_dati["Sessione"].astype(str).str.strip() == str(_sel_top).strip())
                                & (df_dati["Esercizio"].astype(str).str.strip().str.lower() == _es_top_nome.lower())
                            )
                            _df_riep = df_dati.loc[_mask_riep].copy()
                            if not _df_riep.empty:
                                if "N_Serie" in _df_riep.columns:
                                    _df_riep["_ns_ord"] = pd.to_numeric(_df_riep["N_Serie"], errors="coerce").fillna(999)
                                    _df_riep = _df_riep.sort_values("_ns_ord")
                                _voci_riep = []
                                for _idx_r, _rr in _df_riep.iterrows():
                                    _ns_v = _rr.get("N_Serie", "")
                                    _lbl_s = f"S{int(float(_ns_v))}" if str(_ns_v).strip() and pd.notna(pd.to_numeric(_ns_v, errors="coerce")) else "S"
                                    _kg_v = pd.to_numeric(_rr.get("Peso (kg)", 0), errors="coerce")
                                    _rp_v = pd.to_numeric(_rr.get("Ripetizioni", 0), errors="coerce")
                                    _rpe_v = str(_rr.get("RPE / RIR", "") or "").strip()
                                    _nt_v = str(_rr.get("Note", "") or "").strip()
                                    _kg_s = f"{_kg_v:g}kg" if pd.notna(_kg_v) and _kg_v > 0 else "0kg"
                                    _rp_s = f"{int(_rp_v)} rep" if pd.notna(_rp_v) and _rp_v > 0 else ""
                                    _core_s = " × ".join([x for x in [_kg_s, _rp_s] if x])
                                    if _rpe_v:
                                        _core_s += f" @{_rpe_v}"
                                    if _nt_v:
                                        _core_s += f" ({_nt_v})"
                                    _voci_riep.append(f"{_lbl_s}: {_core_s}" if _core_s else _lbl_s)
                                if _voci_riep:
                                    st.caption("✓ Caricato: " + " · ".join(_voci_riep))

                        _n_ser_top = 3
                        import re as _re_top_s
                        _m_top_s = _re_top_s.search(r"(\d+)", str(_st_s or "").strip())
                        _n_ser_top_base = max(1, min(8, int(_m_top_s.group(1)))) if _m_top_s else 3

                        _uid_top = st.session_state.get("_wf_topser_seq", 0) + 1
                        st.session_state["_wf_topser_seq"] = _uid_top
                        _k_top_base = f"wf_topser_{_slug_k(atleta)}_{_slug_k(_sel_top)}_{_slug_k(_es_top_nome)}_{_rt.name}_{_uid_top}"
                        with st.expander(f"🏋️ Carica serie: {_es_top_nome}", expanded=False):
                            _ath_pre_k = str(atleta).strip().lower()
                            _df_pre = pd.DataFrame()
                            if isinstance(df_dati, pd.DataFrame) and not df_dati.empty and _es_top_nome:
                                _mask_pre = (
                                    (df_dati["Atleta"].astype(str).str.strip().str.lower() == _ath_pre_k)
                                    & (df_dati["Data"].astype(str).str.strip().str.slice(0, 10) == str(_dt_top_rif)[:10])
                                    & (df_dati["Sessione"].astype(str).str.strip() == str(_sel_top).strip())
                                    & (df_dati["Esercizio"].astype(str).str.strip().str.lower() == _es_top_nome.lower())
                                )
                                _df_pre = df_dati.loc[_mask_pre].copy()
                                if not _df_pre.empty and "N_Serie" in _df_pre.columns:
                                    _df_pre["_ns_ord"] = pd.to_numeric(_df_pre["N_Serie"], errors="coerce").fillna(999)
                                    _df_pre = _df_pre.sort_values("_ns_ord")

                            _pre_by_idx = {}
                            _max_pre_idx = 0
                            if not _df_pre.empty:
                                for _pos_i, (_, _r_pre) in enumerate(_df_pre.iterrows(), start=1):
                                    _ns_num = pd.to_numeric(_r_pre.get("N_Serie", _pos_i), errors="coerce")
                                    _s_idx = int(_ns_num) if pd.notna(_ns_num) and int(_ns_num) >= 1 else _pos_i
                                    _pre_by_idx[_s_idx] = _r_pre
                                    if _s_idx > _max_pre_idx:
                                        _max_pre_idx = _s_idx

                            _top_extra_k = f"{_k_top_base}_extra_ser"
                            _min_extra_needed = max(0, _max_pre_idx - _n_ser_top_base)
                            if _top_extra_k not in st.session_state:
                                st.session_state[_top_extra_k] = _min_extra_needed
                            elif int(st.session_state.get(_top_extra_k, 0) or 0) < _min_extra_needed:
                                st.session_state[_top_extra_k] = _min_extra_needed
                            _top_extra_val = max(0, int(st.session_state.get(_top_extra_k, 0) or 0))
                            _n_ser_top = _n_ser_top_base + _top_extra_val

                            _pre_sig = "|".join(
                                f"{k}:{v.get('Peso (kg)','')}:{v.get('Ripetizioni','')}:{v.get('RPE / RIR','')}:{v.get('Note','')}"
                                for k, v in sorted(_pre_by_idx.items())
                            )
                            _ptok = hashlib.md5(_pre_sig.encode("utf-8")).hexdigest()[:8] if _pre_sig else "empty"

                            _tc_add, _tc_rem, _tc_inf = st.columns([1.4, 1.4, 2.2])
                            with _tc_add:
                                if st.button("➕ Serie extra", key=f"{_k_top_base}_add", use_container_width=True):
                                    st.session_state[_top_extra_k] = _top_extra_val + 1
                                    st.rerun()
                            with _tc_rem:
                                if _top_extra_val > 0 and st.button("➖ Rimuovi extra", key=f"{_k_top_base}_rem", use_container_width=True):
                                    st.session_state[_top_extra_k] = max(0, _top_extra_val - 1)
                                    st.rerun()
                            with _tc_inf:
                                st.caption(f"Serie in scheda: {_n_ser_top_base}" + (f" (+{_top_extra_val} extra)" if _top_extra_val else ""))

                            with st.form(key=f"{_k_top_base}_form_{_ptok}", clear_on_submit=False):
                                _top_rows_save = []
                                for _idx_t in range(1, _n_ser_top + 1):
                                    _row_s = _pre_by_idx.get(_idx_t)
                                    _kg_init = ""
                                    _rp_init = ""
                                    _rpe_init = ""
                                    _nt_init = ""
                                    if _row_s is not None:
                                        _kg_num = pd.to_numeric(_row_s.get("Peso (kg)", ""), errors="coerce")
                                        if pd.notna(_kg_num) and _kg_num > 0:
                                            _kg_init = f"{_kg_num:g}"
                                        _rp_num = pd.to_numeric(_row_s.get("Ripetizioni", ""), errors="coerce")
                                        if pd.notna(_rp_num) and _rp_num > 0:
                                            _rp_init = f"{int(_rp_num)}"
                                        _rpe_raw = str(_row_s.get("RPE / RIR", "") or "").strip()
                                        if _rpe_raw and _rpe_raw.lower() != "nan":
                                            _rpe_init = _rpe_raw
                                        _nt_raw = str(_row_s.get("Note", "") or "").strip()
                                        if _nt_raw and _nt_raw.lower() != "nan":
                                            _nt_init = _nt_raw
                                    st.markdown(f"**Serie {_idx_t}**")
                                    _tc1, _tc2 = st.columns(2)
                                    with _tc1:
                                        _t_kg_raw = st.text_input(
                                            "Peso (kg)",
                                            value=_kg_init,
                                            placeholder="es. 60 o 62.5",
                                            key=f"{_k_top_base}_kg_{_idx_t}_{_ptok}",
                                        )
                                        try:
                                            _t_kg = max(0.0, float(str(_t_kg_raw).strip().replace(",", "."))) if str(_t_kg_raw).strip() else 0.0
                                        except ValueError:
                                            _t_kg = 0.0
                                    with _tc2:
                                        _t_rp_raw = st.text_input(
                                            "Ripetizioni",
                                            value=_rp_init,
                                            placeholder="es. 8",
                                            key=f"{_k_top_base}_rp_{_idx_t}_{_ptok}",
                                        )
                                        try:
                                            _t_rp = max(0, int(float(str(_t_rp_raw).strip().replace(",", ".")))) if str(_t_rp_raw).strip() else 0
                                        except ValueError:
                                            _t_rp = 0
                                    _tc3, _tc4 = st.columns([1, 2])
                                    with _tc3:
                                        _t_rpe = st.text_input(
                                            "RPE / RIR",
                                            value=_rpe_init,
                                            placeholder="es. 8",
                                            key=f"{_k_top_base}_rpe_{_idx_t}_{_ptok}",
                                        )
                                    with _tc4:
                                        _t_nt = st.text_input(
                                            f"Nota Serie {_idx_t}",
                                            value=_nt_init,
                                            placeholder="Facoltativa...",
                                            key=f"{_k_top_base}_nt_{_idx_t}_{_ptok}",
                                        )
                                    _top_rows_save.append((_idx_t, float(_t_kg), int(_t_rp), _t_rpe.strip(), _t_nt.strip()))

                                if st.form_submit_button(f"Salva serie {_es_top_nome}", key=f"{_k_top_base}_sub_{_ptok}", use_container_width=True):
                                    _da_salvare_t = [
                                        r for r in _top_rows_save if (r[1] > 0 or r[2] > 0 or r[3] or r[4])
                                    ]
                                    if not _da_salvare_t:
                                        st.warning("Compila almeno una serie prima di salvare.")
                                    else:
                                        _ath_c_t = str(atleta).strip().lower()
                                        _pool_ath_t = df_dati[df_dati["Atleta"].astype(str).str.strip().str.lower() == _ath_c_t]
                                        _dt_pool_t = sorted(
                                            set([str(d) for d in _pool_ath_t["Data"].dropna().tolist() if str(d)] + [_dt_top_rif])
                                        )
                                        _sett_t = calcola_settimana_atleta(_dt_top_rif, giorni_sett_attuale, _dt_pool_t)
                                        _mask_t = (
                                            (df_dati["Atleta"].astype(str).str.strip().str.lower() == _ath_c_t)
                                            & (df_dati["Data"].astype(str).str.strip().str.slice(0, 10) == _dt_top_rif[:10])
                                            & (df_dati["Sessione"].astype(str).str.strip() == str(_sel_top).strip())
                                            & (df_dati["Esercizio"].astype(str).str.strip().str.lower() == _es_top_nome.lower())
                                        )
                                        df_dati = df_dati.loc[~_mask_t].copy()
                                        _righe_nuove_t = []
                                        for _ns_t, (_idx_orig_s, _pk, _pr, _prpe, _pnt) in enumerate(_da_salvare_t, start=1):
                                            _1rm_t = calcola_1rm(_pk, _pr)
                                            _righe_nuove_t.append([
                                                _ath_c_t,
                                                _sett_t,
                                                str(_sel_top).strip(),
                                                _es_top_nome,
                                                _ns_t,
                                                _pk,
                                                1,
                                                _pr,
                                                _prpe,
                                                _1rm_t,
                                                _dt_top_rif,
                                                _pnt,
                                            ])
                                        df_dati = pd.concat([df_dati, pd.DataFrame(_righe_nuove_t, columns=COLONNE_DATI)], ignore_index=True)
                                        salva_csv_sicuro(df_dati, FILE_DATI)
                                        st.session_state.pop("__gs_cache_carichi_atleti", None)
                                        st.session_state.pop(f"{_k_top_base}_prefill_sig", None)
                                        st.session_state["_rp_serie_salvate_ok"] = f"Aggiornate {len(_da_salvare_t)} serie per {_es_top_nome} ({_sel_top})!"
                                        st.rerun()
    render_cronometro()
    render_box_macros_atleta(df_macros, atleta)

    # --- SEZIONE COMPATTA E CHIUSA ALL'AVVIO: DOCUMENTI E FOTO DAL COACH ---
    _ath_f_id = str(atleta).strip().lower()
    _img_exts = {".png", ".jpg", ".jpeg", ".webp"}
    _doc_exts = {".pdf", ".txt", ".csv", ".doc", ".docx", ".xls", ".xlsx"}
    mia_scheda_coach = df_scheda[df_scheda["Atleta"].astype(str).str.strip().str.lower() == str(atleta).strip().lower()]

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
                salva_csv_sicuro(df_utenti, FILE_UTENTI)
            df_dati, df_diario, df_profilo = riallinea_settimane_atleta(
                df_dati, df_diario, df_profilo, atleta, nuovi_giorni_sett
            )
            salva_csv_sicuro(df_dati, FILE_DATI)
            salva_csv_sicuro(df_diario, FILE_DIARIO)
            salva_csv_sicuro(df_profilo, FILE_PROFILO)
            st.success(
                f"Impostati {nuovi_giorni_sett} giorni a settimana e ricalcolate le settimane dalla Settimana 1."
            )
            st.rerun()

    if "Email" not in df_utenti.columns:
        df_utenti["Email"] = ""
    df_utenti["Email"] = df_utenti["Email"].fillna("").astype(str).str.strip()
    mask_ath_acc = df_utenti["Username"].astype(str).str.strip().str.lower() == str(atleta).strip().lower()
    if mask_ath_acc.any():
        email_corr = str(df_utenti.loc[mask_ath_acc, "Email"].iloc[0]).strip()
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

    with st.expander("📩 Invia foto o PDF al Coach", expanded=False):
        u_in = st.file_uploader("Carica foto o PDF per il Coach", type=["png", "jpg", "jpeg", "webp", "pdf"], accept_multiple_files=True, key=f"up_a2c_{str(atleta).strip().lower()}")
        n_in = st.text_input("Nota opzionale", key=f"note_a2c_{str(atleta).strip().lower()}")
        if u_in and st.button("📤 Invia al Coach", key=f"btn_a2c_{str(atleta).strip().lower()}", use_container_width=True):
            out_d = Path("file_coach") / str(atleta).strip().lower() / "da_atleta"
            out_d.mkdir(parents=True, exist_ok=True)
            tg = "".join(c if c.isalnum() or c in "_-" else "_" for c in n_in.strip()).strip("_")
            _drv_ok_cnt = 0
            _drv_errs = []
            for idx, obj in enumerate(u_in, 1):
                ext = Path(obj.name).suffix.lower() or ".pdf"
                nm = f"{datetime.date.today().isoformat()}_{tg}_{idx}" if tg else f"{datetime.date.today().isoformat()}_{idx}_{Path(obj.name).stem}"
                _final_name = "".join(c if c.isalnum() or c in "_-" else "_" for c in nm) + ext
                _raw_bytes = obj.getvalue()
                (out_d / _final_name).write_bytes(_raw_bytes)
                _ok_d, _info_d = _rp_salva_file_drive(
                    _raw_bytes,
                    _final_name,
                    str(atleta).strip().lower(),
                    getattr(obj, "type", "") or "",
                )
                if _ok_d:
                    _drv_ok_cnt += 1
                else:
                    _drv_errs.append(f"{_final_name}: {_info_d}")
            if _drv_ok_cnt == len(u_in):
                st.success(f"Inviato al Coach e salvato su Google Drive ({_drv_ok_cnt} file)!")
            elif _drv_ok_cnt > 0:
                st.warning(f"Salvato in locale ({len(u_in)} file), ma {len(_drv_errs)} non caricato/i su Drive: {'; '.join(_drv_errs)}")
            else:
                st.warning(f"File salvati in locale, ma caricamento su Google Drive non riuscito: {'; '.join(_drv_errs)}")
            st.rerun()
# --- TAB 1: REGISTRAZIONE SINGOLE SERIE ---
    _v=["➕ Registra Serie","🏋️ Scheda di allenamento","🩺 Voto, Fatica, Stress & Note","⚖️ Peso, Altezza & Digestione","💬 Chat","👤 Profilo","ℹ️ Coach & Info"]
    if "nav_ath_attiva" not in st.session_state: st.session_state["nav_ath_attiva"]=None
    @st.fragment
    def _rp_ath_accordion():
        _cur=st.session_state.get("nav_ath_attiva")
        _sec_fns={"➕ Registra Serie": _rp_ath_sec_0, "🏋️ Scheda di allenamento": _rp_ath_sec_1, "🩺 Voto, Fatica, Stress & Note": _rp_ath_sec_2, "⚖️ Peso, Altezza & Digestione": _rp_ath_sec_3, "💬 Chat": _rp_ath_sec_4, "👤 Profilo": _rp_ath_sec_5, "ℹ️ Coach & Info": _rp_ath_sec_6}
        for _r in range(0,len(_v),2):
            _cs=st.columns(2)
            for _c in range(2):
                if _r+_c<len(_v):
                    _it=_v[_r+_c]; _on=(_cur==_it)
                    with _cs[_c]:
                        if st.button(("▼ " if _on else "▶ ")+_it,key=f"ba_{_r+_c}",use_container_width=True,type="primary" if _on else "secondary"):
                            st.session_state["nav_ath_attiva"]=None if _on else _it
                            st.rerun(scope="fragment")
            _cur_after=st.session_state.get("nav_ath_attiva")
            for _c in range(2):
                if _r+_c<len(_v) and _cur_after==_v[_r+_c]:
                    _msg_ok_s = st.session_state.pop("_rp_serie_salvate_ok", None)
                    if _msg_ok_s:
                        st.toast(_msg_ok_s, icon="✅")
                        st.success(f"✅ {_msg_ok_s}")
                    _sec_fns[_v[_r+_c]]()
    _rp_ath_accordion()
    render_box_vitastrong()

    st.markdown(
        """
        <div class="rp-card-soft">
            <strong>RP Coaching</strong><br/>
            <small>Sotto la guida del branco non esistono limiti, solo nuovi traguardi da conquistare: stringi i denti, spingi oltre ogni ostacolo e fai ruggire la tua forza ad ogni singola ripetizione.</small>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.markdown("""
<style>
  [data-testid="stToolbar"], [data-testid="stDecoration"], [data-testid="stStatusWidget"], #MainMenu, header[data-testid="stHeader"] {
    display: none !important;
    visibility: hidden !important;
  }
  .stApp, [data-testid="stAppViewContainer"], .main .block-container {
    padding-top: 0.75rem !important;
  }
</style>
""", unsafe_allow_html=True)

# === LUPO INTRO A FINE PAGINA ===
_render_lupo_intro_top()
