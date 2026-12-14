import plotly.express as px
import streamlit as st

import data
import ui

ui.setup("Жанри та формати релізів")
region, d1, d2 = ui.filters()

st.subheader("Q2. Частка жанрів у прослуховуваннях")
share = ui.safe(data.genre_share, d1, d2)
fig = px.bar(share, x="region", y="share_pct", color="genre", text_auto=".0f",
             labels={"region": "Регіон", "share_pct": "Частка прослуховувань, %", "genre": "Жанр"})
st.plotly_chart(ui.style(fig, 460), width="stretch")

left, right = st.columns(2)
with left:
    st.subheader("Q6. Треки, сильніші за свій жанр")
    above = ui.safe(data.above_genre, region, 15)
    st.dataframe(above, hide_index=True, width="stretch",
                 column_config={"above_pct": st.column_config.ProgressColumn(
                     "Вище середнього, %", format="%.0f", min_value=0,
                     max_value=float(above["above_pct"].max() or 1))})
with right:
    st.subheader("Q8. Формат релізу і результат")
    min_t = st.slider("Мінімум треків у групі", 1, 20, 3)
    fmt = ui.safe(data.release_formats, region, min_t)
    fig = px.scatter(fmt, x="avg_days_in_chart", y="avg_best_position", size="tracks",
                     color="duration_group", symbol="explicit_label", hover_data=["record_type"],
                     labels={"avg_days_in_chart": "Середньо днів у чарті", "avg_best_position": "Середня найкраща позиція",
                             "duration_group": "Тривалість", "explicit_label": "Позначка"})
    fig.update_yaxes(autorange="reversed")
    st.plotly_chart(ui.style(fig, 420), width="stretch")
