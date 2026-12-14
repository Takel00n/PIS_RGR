from datetime import date

import plotly.express as px
import streamlit as st

import data
import ui

ui.setup("Пошук перспективних артистів")
region, d1, d2 = ui.filters(with_dates=False)

c1, c2 = st.columns(2)
split = c1.date_input("Дата поділу «до / після»", value=date(2021, 7, 1))
max_fans = c2.select_slider("Максимум фанів у Deezer", options=[50_000, 200_000, 500_000, 1_000_000,
                                                                  2_000_000, 5_000_000, 20_000_000],
                            value=2_000_000, format_func=lambda v: f"{v:,}".replace(",", " "))

st.subheader("Q4. Зростання прослуховувань при невеликій фан-базі")
rising = ui.safe(data.rising_artists, region, split, max_fans, 25)
if rising.empty:
    st.info("Немає артистів під ці умови.")
else:
    fig = px.scatter(rising, x="nb_fans", y="growth_x", size="streams_after", hover_name="artist",
                     log_x=True, labels={"nb_fans": "Фанів у Deezer, осіб (лог. шкала)",
                                         "growth_x": "Зростання прослуховувань, разів",
                                         "streams_after": "Прослуховувань після"})
    st.plotly_chart(ui.style(fig), width="stretch")
    st.dataframe(rising, hide_index=True, width="stretch")

left, right = st.columns(2)
with left:
    st.subheader("Q10. Охоплення країн")
    min_r = st.slider("Мінімум країн", 1, 4, 3)
    st.dataframe(ui.safe(data.reach, min_r, 20), hide_index=True, width="stretch")
with right:
    st.subheader("Q5. Довгожителі чарту")
    life = ui.safe(data.longevity, region, 15)
    fig = px.bar(life.sort_values("days_in_chart"), x="days_in_chart", y="title", orientation="h",
                 color="genre", labels={"days_in_chart": "Днів у чарті", "title": "", "genre": "Жанр"})
    st.plotly_chart(ui.style(fig, 480), width="stretch")
