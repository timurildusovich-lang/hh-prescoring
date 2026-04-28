from __future__ import annotations

from typing import Any

import streamlit as st

from src.llm.client import score_with_llm
from src.pdf.extract import extract_text_from_pdf
from src.schemas import HistoryRecord
from src.scoring import build_final_result, normalize_weights
from src.storage import append_history, load_history_df, now_iso
from src.text.clean import prepare_resume_text


def _inject_css() -> None:
    st.markdown(
        """
        <style>
          .block-container { padding-top: 2rem; padding-bottom: 2rem; }
          .score-pill {
            display: inline-block;
            padding: 0.3rem 0.7rem;
            border-radius: 999px;
            background: rgba(99, 102, 241, 0.15);
            border: 1px solid rgba(99, 102, 241, 0.35);
            font-weight: 700;
          }
          .muted { opacity: 0.7; }
          .kpi { font-size: 0.95rem; }
          .kpi b { font-size: 1.25rem; }
        </style>
        """,
        unsafe_allow_html=True,
    )


def _list_block(title: str, items: list[str]) -> None:
    st.markdown(f"**{title}**")
    if not items:
        st.markdown('<div class="muted">Нет данных</div>', unsafe_allow_html=True)
        return
    for it in items:
        st.write(f"- {it}")


def _score_color(score: int) -> str:
    if score >= 80:
        return "#16a34a"
    if score >= 60:
        return "#2563eb"
    if score >= 40:
        return "#d97706"
    return "#dc2626"


def _render_candidate_result(name: str, file_name: str | None, result: Any) -> None:
    score = int(result["score"])
    color = _score_color(score)
    label = f"{name}" + (f" — {file_name}" if file_name else "")
    with st.expander(label, expanded=True):
        st.markdown(
            f'<div class="kpi">Итоговая оценка: '
            f'<span class="score-pill" style="border-color:{color};">{score}/100</span>'
            f"</div>",
            unsafe_allow_html=True,
        )
        c1, c2, c3 = st.columns(3)
        with c1:
            _list_block("Сильные стороны", result["strengths"])
        with c2:
            _list_block("Слабые стороны", result["weaknesses"])
        with c3:
            _list_block("Чего не хватает", result["missing_skills"])
        st.markdown("**Краткое резюме**")
        st.write(result["summary"])


st.set_page_config(page_title="ИИ-прескоринг кандидатов", layout="wide")
_inject_css()

st.title("ИИ-прескоринг кандидатов")
st.caption("Загрузите резюме и описание вакансии — получите прескоринг и рекомендации.")

with st.sidebar:
    st.subheader("Настройки весов")
    hard_w = st.slider("Хард скиллс вес (%)", min_value=0, max_value=100, value=50, step=1)
    exp_w = st.slider("Опыт вес (%)", min_value=0, max_value=100, value=30, step=1)
    soft_w = st.slider("Софт скиллс вес (%)", min_value=0, max_value=100, value=20, step=1)
    total = hard_w + exp_w + soft_w
    st.markdown(f"**Сумма:** {total}%")
    st.markdown('<div class="muted">Если сумма не равна 100%, веса будут автоматически нормализованы.</div>', unsafe_allow_html=True)

tab_score, tab_history = st.tabs(["Оценка", "История"])

with tab_score:
    vacancy_text = st.text_area("Описание вакансии", height=200, placeholder="Вставьте описание вакансии…")

    col_a, col_b = st.columns([2, 3])
    with col_a:
        candidate_name = st.text_input("Имя кандидата", placeholder="Например: Иван Иванов")
        uploaded_files = st.file_uploader(
            "Загрузите PDF-резюме (можно несколько)",
            type=["pdf"],
            accept_multiple_files=True,
        )
    with col_b:
        pasted_resume = st.text_area(
            "Или вставьте описание: текст резюме",
            height=200,
            placeholder="Вставьте текст резюме…",
        )

    btn = st.button("Оценить", type="primary")

    if btn:
        if not vacancy_text.strip():
            st.error("Заполните описание вакансии.")
            st.stop()
        if not candidate_name.strip():
            st.error("Введите имя кандидата.")
            st.stop()

        sources: list[dict[str, Any]] = []
        if uploaded_files:
            for f in uploaded_files:
                sources.append({"source": "pdf", "file": f, "file_name": f.name})
        if pasted_resume.strip():
            sources.append({"source": "pasted_text", "text": pasted_resume, "file_name": None})

        if not sources:
            st.error("Загрузите хотя бы один PDF или вставьте текст резюме.")
            st.stop()

        w = normalize_weights(hard_w, exp_w, soft_w)
        weights_for_history = {"hard": w.hard, "experience": w.experience, "soft": w.soft}

        st.divider()
        st.subheader("Результаты")

        for item in sources:
            file_name = item.get("file_name")
            try:
                if item["source"] == "pdf":
                    raw = extract_text_from_pdf(item["file"])
                else:
                    raw = item["text"]
                resume_text = prepare_resume_text(raw, max_chars=6000)

                with st.spinner(f"Оцениваю: {file_name or 'вставленный текст'}"):
                    llm_out = score_with_llm(
                        vacancy_text=vacancy_text,
                        candidate_name=candidate_name,
                        resume_text=resume_text,
                    )

                final = build_final_result(llm_out, w)
                final_dict = final.model_dump()

                _render_candidate_result(candidate_name, file_name, final_dict)

                record = HistoryRecord(
                    ts_iso=now_iso(),
                    candidate_name=candidate_name,
                    source=item["source"],
                    file_name=file_name,
                    vacancy_text=vacancy_text.strip(),
                    weights=weights_for_history,
                    llm=llm_out,
                    result=final,
                )
                append_history(record)
            except Exception as e:
                st.error(f"Ошибка при обработке {file_name or 'вставленного текста'}: {e}")

with tab_history:
    st.subheader("История оценок")
    df = load_history_df()
    if df.empty:
        st.info("История пока пустая. Сначала выполните оценку кандидата.")
    else:
        cols = st.columns(3)
        with cols[0]:
            q_name = st.text_input("Фильтр по имени", placeholder="Начните ввод…", key="hist_name")
        with cols[1]:
            q_source = st.selectbox("Источник", options=["all", "pdf", "pasted_text"], index=0)
        with cols[2]:
            limit = st.number_input("Показать последних", min_value=10, max_value=500, value=100, step=10)

        view = df.copy()
        if q_name.strip():
            view = view[view.get("candidate_name", "").astype(str).str.contains(q_name, case=False, na=False)]
        if q_source != "all":
            view = view[view.get("source", "").astype(str) == q_source]

        if "ts_iso" in view.columns:
            view = view.sort_values("ts_iso", ascending=False)

        view = view.head(int(limit))

        show_cols = [c for c in ["ts_iso", "candidate_name", "source", "file_name", "result.score"] if c in view.columns]
        st.dataframe(view[show_cols], use_container_width=True, hide_index=True)

        st.markdown("**Детали (JSON)**")
        idx = st.number_input("Номер строки (0..)", min_value=0, max_value=max(len(view) - 1, 0), value=0, step=1)
        if len(view) > 0:
            row = view.iloc[int(idx)].to_dict()
            st.json(row)

