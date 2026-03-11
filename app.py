import streamlit as st
import pandas as pd
import plotly.express as px

# -----------------------------------------------------
# PAGE CONFIG
# -----------------------------------------------------
st.set_page_config(page_title="Talking Rabbitt", layout="wide")

# -----------------------------------------------------
# SESSION MEMORY
# -----------------------------------------------------
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# -----------------------------------------------------
# HEADER
# -----------------------------------------------------
st.title("🐰 Talking Rabbitt")
st.caption("Conversational AI Workspace for Business Data")

st.write("Upload your dataset and explore insights by interacting with the dashboard.")

# -----------------------------------------------------
# FILE UPLOAD
# -----------------------------------------------------
uploaded_file = st.file_uploader("Upload CSV Dataset", type=["csv"])

if uploaded_file:

    df = pd.read_csv(uploaded_file)

    numeric_cols = df.select_dtypes(include="number").columns

    if len(numeric_cols) == 0:
        st.error("Dataset must contain at least one numeric column.")
        st.stop()

    metric = numeric_cols[0]

    # -----------------------------------------------------
    # DASHBOARD LAYOUT
    # -----------------------------------------------------
    dashboard, assistant = st.columns([4,1])

    # =====================================================
    # LEFT SIDE → ANALYTICS DASHBOARD
    # =====================================================
    with dashboard:

        st.subheader("📊 Data Workspace")

        st.dataframe(df, use_container_width=True)

        st.divider()

        # -------------------------------------------------
        # DATASET SUMMARY
        # -------------------------------------------------
        st.subheader("Dataset Summary")

        c1, c2, c3 = st.columns(3)

        c1.metric("Rows", df.shape[0])
        c2.metric("Columns", df.shape[1])
        c3.metric("Numeric Fields", len(numeric_cols))

        st.divider()

        # -------------------------------------------------
        # BUSINESS METRICS
        # -------------------------------------------------
        st.subheader("Business Metrics")

        m1, m2, m3 = st.columns(3)

        m1.metric("Total", round(df[metric].sum(),2))
        m2.metric("Average", round(df[metric].mean(),2))
        m3.metric("Max Value", round(df[metric].max(),2))

        st.success(f"Top performer: {df.loc[df[metric].idxmax()][df.columns[0]]}")
        st.warning(f"Lowest performer: {df.loc[df[metric].idxmin()][df.columns[0]]}")

        st.divider()

        # -------------------------------------------------
        # INTERACTIVE VISUALIZATION
        # -------------------------------------------------
        st.subheader("Interactive Visualization")

        x_axis = st.selectbox("Select X Axis", df.columns)
        y_axis = st.selectbox("Select Y Axis", numeric_cols)

        chart_type = st.radio(
            "Chart Type",
            ["Bar Chart", "Line Chart", "Scatter Chart"],
            horizontal=True
        )

        if chart_type == "Bar Chart":

            fig = px.bar(df, x=x_axis, y=y_axis, title="Bar Chart")
            st.plotly_chart(fig, use_container_width=True)

        elif chart_type == "Line Chart":

            fig = px.line(df, x=x_axis, y=y_axis, title="Trend Chart")
            st.plotly_chart(fig, use_container_width=True)

        elif chart_type == "Scatter Chart":

            fig = px.scatter(df, x=x_axis, y=y_axis, title="Scatter Plot")
            st.plotly_chart(fig, use_container_width=True)

        st.divider()

        # -------------------------------------------------
        # AI DATA STORY
        # -------------------------------------------------
        if st.button("Generate AI Insight Story"):

            best = df.loc[df[metric].idxmax()]
            worst = df.loc[df[metric].idxmin()]

            st.subheader("AI Insight Summary")

            st.write(
                f"""
This dataset highlights performance differences across categories.

• **Best performer:** {best[df.columns[0]]} with value **{best[metric]}**

• **Lowest performer:** {worst[df.columns[0]]} with value **{worst[metric]}**

Average value across the dataset is **{round(df[metric].mean(),2)}**.

**Recommendation:**  
Investigate why the top performer is successful and apply similar strategies
to improve the lowest performing category.
"""
            )

    # =====================================================
    # RIGHT SIDE → AI ASSISTANT
    # =====================================================
    with assistant:

        st.subheader("🤖 Data Assistant")

        st.caption("Ask questions about your dataset")

        st.write("Suggested questions:")

        st.write("• Which category has highest value?")
        st.write("• What is the average value?")
        st.write("• Show the trend")
        st.write("• Give insights")

        question = st.chat_input("Ask a question")

        if question:

            st.session_state.chat_history.append(("user", question))

            q = question.lower()

            if "highest" in q or "best" in q:

                row = df.loc[df[metric].idxmax()]
                answer = f"{row[df.columns[0]]} has the highest value ({row[metric]})."

            elif "lowest" in q or "worst" in q:

                row = df.loc[df[metric].idxmin()]
                answer = f"{row[df.columns[0]]} has the lowest value ({row[metric]})."

            elif "average" in q:

                answer = f"The average value is {round(df[metric].mean(),2)}."

            elif "total" in q:

                answer = f"The total value is {round(df[metric].sum(),2)}."

            elif "trend" in q:

                fig = px.line(df, x=df.columns[0], y=metric)
                st.plotly_chart(fig, use_container_width=True)

                answer = "Displayed the trend chart."

            elif "insight" in q:

                best = df.loc[df[metric].idxmax()]

                answer = f"""
Key Insight:

The strongest category currently is **{best[df.columns[0]]}**
with performance value **{best[metric]}**.

Recommendation:
Focus on strategies used by this category and replicate them.
"""

            else:

                answer = "Try asking about highest value, average, trend, or insights."

            st.session_state.chat_history.append(("assistant", answer))

        for role, msg in st.session_state.chat_history:

            if role == "user":
                st.chat_message("user").write(msg)
            else:
                st.chat_message("assistant").write(msg)

else:

    st.info("Upload a CSV dataset to start the analysis workspace.")