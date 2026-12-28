import altair as alt
import pandas as pd
import streamlit as st

from src.build_features import SENSORS
from src.data import load_split
from src.predict import predict_rul

st.title("Turbofan Engine Health")


@st.cache_data
def load_data():
    return load_split("data/raw/test_FD001.txt")


test = load_data()
unit = st.selectbox("Engine", sorted(test.unit.unique()))
engine = test[test.unit == unit].reset_index(drop=True)

# predict after each cycle, using only the readings available up to then
predictions = [predict_rul(engine.iloc[:i]) for i in range(1, len(engine) + 1)]

st.metric("Predicted cycles remaining", f"{predictions[-1]:.0f}")

st.subheader("Predicted RUL over time")
st.line_chart(pd.DataFrame({"Predicted RUL": predictions}, index=engine.cycle))

st.subheader("Sensor readings")
sensor = st.selectbox("Sensor", SENSORS)
chart = alt.Chart(engine).mark_line().encode(
    x="cycle",
    y=alt.Y(sensor, scale=alt.Scale(zero=False)),
)
st.altair_chart(chart)