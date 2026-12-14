import plotly.express as px
import streamlit as st

import data
import ui

ui.setup("Лейбли та промо-кампанії")
region, d1, d2 = ui.filters(with_dates=False)

st.subheader("Q3. Портфель лейблів у чарті")
min_t = st.slider("Мінімум треків лейблу в чарті", 1, 30, 3)
lab = ui.safe(data.label_portfolio, region, min_t)
fig = px.bar(lab.head(15), x="label", y=lab.head(15)["total_streams"] / 1e6, color="avg_position",
             color_continuous_scale="Greens_r",
             labels={"label": "Лейбл", "y": "Прослуховувань, млн", "avg_position": "Сер. позиція"})
st.plotly_chart(ui.style(fig), width="stretch")

st.subheader("Q7. Вартість 1000 прослуховувань за каналами")
st.caption("Промо-кампанії — синтетичні дані, прив'язані до реальних дат релізів (див. РГР 2).")
roi = ui.safe(data.promo_roi, 1)
c1, c2 = st.columns([3, 2])
fig = px.bar(roi, x="channel", y="cost_per_1000", text_auto=".2f",
             labels={"channel": "Канал", "cost_per_1000": "USD за 1000 прослуховувань"})
c1.plotly_chart(ui.style(fig), width="stretch")
c2.dataframe(roi, hide_index=True, width="stretch")
