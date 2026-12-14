"""Спільні елементи інтерфейсу: бічна панель фільтрів, стиль графіків, обробка помилок."""
from datetime import date

import plotly.express as px
import streamlit as st

import data

PALETTE = ["#1DB954", "#2E77D0", "#F59B23", "#AF2896", "#E8115B", "#509BF5", "#7D4B32", "#148A08"]


def setup(title: str):
    st.set_page_config(page_title=f"ReleasePulse · {title}", page_icon="🎧", layout="wide")
    st.title(title)


def filters(with_dates: bool = True):
    """Регіон і період у бічній панелі; значення зберігаються між сторінками."""
    try:
        regs = data.regions()
    except data.DataError as e:
        st.error(f"Не вдалося отримати дані: {e}")
        st.stop()
    names = regs["region"].tolist()
    st.sidebar.header("Фільтри")
    region = st.sidebar.selectbox("Регіон", names, key="region",
                                  index=names.index("Global") if "Global" in names else 0)
    lo = date.fromisoformat(str(regs["date_from"].min())[:10])
    hi = date.fromisoformat(str(regs["date_to"].max())[:10])
    period = (lo, hi)
    if with_dates:
        period = st.sidebar.date_input("Період", value=(lo, hi), min_value=lo, max_value=hi, key="period")
        if len(period) != 2:
            st.sidebar.info("Оберіть кінцеву дату")
            st.stop()
    st.sidebar.caption(f"Джерело даних: {'REST API' if data.MODE == 'api' else 'PostgreSQL напряму'}")
    return region, period[0], period[1]


def style(fig, height: int = 420):
    fig.update_layout(height=height, margin=dict(l=10, r=10, t=50, b=10), legend_title_text="",
                      font=dict(size=13), colorway=PALETTE)
    return fig


def safe(fn, *args, **kwargs):
    try:
        return fn(*args, **kwargs)
    except data.DataError as e:
        st.error(str(e))
        st.stop()


px.defaults.color_discrete_sequence = PALETTE
