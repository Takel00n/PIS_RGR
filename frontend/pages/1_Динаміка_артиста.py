import plotly.express as px
import streamlit as st

import data
import ui

ui.setup("Динаміка артиста")
ui.filters(with_dates=False)

q = st.text_input("Пошук артиста", placeholder="Почніть вводити ім'я…")
found = ui.safe(data.find_artists, q, 50)
if found.empty:
    st.info("Артистів не знайдено.")
    st.stop()
options = dict(zip(found["name"] + "  (" + (found["total_streams"] / 1e6).round(0).astype(int).astype(str)
                   + " млн)", found["artist_id"]))
choice = st.selectbox("Артист", list(options))
wk = ui.safe(data.weekly, int(options[choice]))

st.subheader("Q9. Тижневі прослуховування по регіонах")
fig = px.line(wk, x="week", y="streams", color="region", markers=True,
              labels={"week": "Тиждень", "streams": "Прослуховувань за тиждень, разів", "region": "Регіон"})
st.plotly_chart(ui.style(fig), width="stretch")

st.subheader("Найкраща позиція за тиждень")
fig = px.line(wk, x="week", y="best_position", color="region",
              labels={"week": "Тиждень", "best_position": "Позиція в чарті", "region": "Регіон"})
fig.update_yaxes(autorange="reversed")
st.plotly_chart(ui.style(fig, 360), width="stretch")
