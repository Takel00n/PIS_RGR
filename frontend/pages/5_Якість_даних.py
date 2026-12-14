import streamlit as st

import data
import ui

ui.setup("Якість даних")
st.caption("Перевірки для інженера даних: дублікати та бізнес-правила.")
checks = ui.safe(data.quality)
cols = st.columns(len(checks))
for col, c in zip(cols, checks):
    col.metric(c["description"], c["problems"])
for c in checks:
    with st.expander(f"{c['description']} — {c['problems']}", expanded=c["problems"] > 0):
        if c["sample"].empty:
            st.success("Порушень не знайдено.")
        else:
            st.dataframe(c["sample"], hide_index=True, width="stretch")
