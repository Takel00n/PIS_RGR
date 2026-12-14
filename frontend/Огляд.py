"""ReleasePulse — головна сторінка дашборду: ключові показники і топ треків регіону."""
import plotly.express as px
import streamlit as st

import data
import ui

ui.setup("ReleasePulse — огляд чартів")
region, d1, d2 = ui.filters()

top = ui.safe(data.top_tracks, region, d1, d2, 15)
if top.empty:
    st.warning("За обраний період немає записів чарту.")
    st.stop()

c1, c2, c3, c4 = st.columns(4)
leader = top.iloc[0]
c1.metric("Трек №1 за прослуховуваннями", leader["title"][:28])
c2.metric("Прослуховувань у лідера, млн", f"{leader['total_streams'] / 1e6:,.1f}")
c3.metric("Днів у чарті в лідера", int(leader["days_in_chart"]))
c4.metric("Сумарно в топ-15, млн", f"{top['total_streams'].sum() / 1e6:,.0f}")

st.subheader("Q1. Топ-15 треків за прослуховуваннями")
plot = top.assign(label=top["title"].str[:30] + " — " + top["artist"],
                  streams_m=top["total_streams"] / 1e6)
fig = px.bar(plot.sort_values("streams_m"), x="streams_m", y="label", orientation="h",
             hover_data=["album", "days_in_chart", "best_position"],
             labels={"streams_m": "Прослуховувань, млн", "label": ""},
             title=f"{region}: {d1:%d.%m.%Y} – {d2:%d.%m.%Y}")
st.plotly_chart(ui.style(fig, 520), width="stretch")
st.dataframe(top.drop(columns=["track_id"]), hide_index=True, width="stretch")
