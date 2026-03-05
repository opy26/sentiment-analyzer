import streamlit as st
from textblob import TextBlob
import pandas as pd
import plotly.graph_objs as go
import plotly.express as px
from datetime import datetime

st.set_page_config(page_title="Sentiment Analyzer", page_icon="🧠", layout="wide")

st.markdown("""
    <style>
    .stApp { background-color: #0d0d1a; color: #e0e0e0; }
    .result-box {
        padding: 20px;
        border-radius: 12px;
        text-align: center;
        font-size: 22px;
        font-weight: bold;
        margin: 10px 0;
    }
    .positive { background-color: #0a3d0a; border: 2px solid #00ff88; color: #00ff88; }
    .negative { background-color: #3d0a0a; border: 2px solid #ff4444; color: #ff4444; }
    .neutral  { background-color: #1a1a3d; border: 2px solid #aaaaff; color: #aaaaff; }
    div[data-testid="metric-container"] {
        background-color: #16213e;
        border: 1px solid #2a2a5a;
        border-radius: 12px;
        padding: 15px;
    }
    </style>
""", unsafe_allow_html=True)

st.markdown("<h1 style='text-align:center; color:#e0e0e0;'>🧠 AI-Based Sentiment Analyzer</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align:center; color:#888;'>Analyze the emotion behind any text — reviews, tweets, feedback and more</p>", unsafe_allow_html=True)
st.markdown("---")

with st.sidebar:
    st.markdown("## ⚙️ Options")
    mode = st.radio("Choose Mode", ["Single Text", "Multiple Texts", "CSV Upload"])
    st.markdown("---")
    st.markdown("### 💡 Example Texts")
    examples = [
        "I absolutely love this product!",
        "This is the worst experience ever.",
        "The package arrived on time.",
        "Not bad, could be better.",
        "Absolutely fantastic service!",
        "I am very disappointed with the quality."
    ]
    for ex in examples:
        st.caption(f"• {ex}")

def analyze(text):
    blob = TextBlob(text)
    polarity     = round(blob.sentiment.polarity, 3)
    subjectivity = round(blob.sentiment.subjectivity, 3)

    if polarity > 0.1:
        label = "Positive 😊"
        css   = "positive"
    elif polarity < -0.1:
        label = "Negative 😞"
        css   = "negative"
    else:
        label = "Neutral 😐"
        css   = "neutral"

    return {
        "text":         text,
        "label":        label,
        "css":          css,
        "polarity":     polarity,
        "subjectivity": subjectivity,
    }

if mode == "Single Text":
    st.markdown("### ✍️ Enter your text below")
    user_input = st.text_area("", placeholder="Type or paste any text here...", height=150)

    if st.button("🔍 Analyze Sentiment"):
        if user_input.strip() == "":
            st.warning("⚠️ Please enter some text first!")
        else:
            result = analyze(user_input)

            st.markdown("---")
            st.markdown("### 📊 Result")

            c1, c2, c3 = st.columns(3)
            c1.metric("🎯 Sentiment",    result["label"])
            c2.metric("📈 Polarity",     result["polarity"],     help="-1 = Very Negative, +1 = Very Positive")
            c3.metric("🧩 Subjectivity", result["subjectivity"], help="0 = Objective, 1 = Very Subjective")

            st.markdown(f"<div class='result-box {result['css']}'>{result['label']}</div>", unsafe_allow_html=True)

            st.markdown("#### 🔎 Polarity Meter")
            gauge = go.Figure(go.Indicator(
                mode  = "gauge+number",
                value = result["polarity"],
                title = {"text": "Sentiment Polarity", "font": {"color": "#e0e0e0"}},
                gauge = {
                    "axis":  {"range": [-1, 1], "tickcolor": "#e0e0e0"},
                    "bar":   {"color": "#00aaff"},
                    "steps": [
                        {"range": [-1,   -0.1], "color": "#3d0a0a"},
                        {"range": [-0.1,  0.1], "color": "#1a1a3d"},
                        {"range": [0.1,   1  ], "color": "#0a3d0a"},
                    ],
                    "threshold": {
                        "line":      {"color": "white", "width": 4},
                        "thickness": 0.75,
                        "value":     result["polarity"]
                    }
                }
            ))
            gauge.update_layout(paper_bgcolor="#0d0d1a", font={"color": "#e0e0e0"}, height=300)
            st.plotly_chart(gauge, use_container_width=True)

elif mode == "Multiple Texts":
    st.markdown("### 📝 Enter multiple texts (one per line)")
    bulk_input = st.text_area("", placeholder="Text 1\nText 2\nText 3...", height=200)

    if st.button("🔍 Analyze All"):
        lines = [l.strip() for l in bulk_input.strip().split("\n") if l.strip()]
        if not lines:
            st.warning("⚠️ Please enter at least one line!")
        else:
            results = [analyze(l) for l in lines]
            df = pd.DataFrame(results)[["text", "label", "polarity", "subjectivity"]]
            df.columns = ["Text", "Sentiment", "Polarity", "Subjectivity"]

            st.markdown("---")
            st.markdown("### 📊 Results Table")
            st.dataframe(df, use_container_width=True)

            counts = df["Sentiment"].value_counts().reset_index()
            counts.columns = ["Sentiment", "Count"]
            colors = []
            for s in counts["Sentiment"]:
                if "Positive" in s:
                    colors.append("#00ff88")
                elif "Negative" in s:
                    colors.append("#ff4444")
                else:
                    colors.append("#aaaaff")

            bar = go.Figure(go.Bar(
                x=counts["Sentiment"],
                y=counts["Count"],
                marker_color=colors,
                text=counts["Count"],
                textposition="auto"
            ))
            bar.update_layout(
                title="Sentiment Distribution",
                paper_bgcolor="#0d0d1a",
                plot_bgcolor="#16213e",
                font=dict(color="#e0e0e0"),
                height=350
            )
            st.plotly_chart(bar, use_container_width=True)

            pie = px.pie(
                counts, values="Count", names="Sentiment",
                color="Sentiment",
                color_discrete_map={
                    "Positive 😊": "#00ff88",
                    "Negative 😞": "#ff4444",
                    "Neutral 😐":  "#aaaaff"
                },
                title="Sentiment Share"
            )
            pie.update_layout(paper_bgcolor="#0d0d1a", font=dict(color="#e0e0e0"))
            st.plotly_chart(pie, use_container_width=True)

elif mode == "CSV Upload":
    st.markdown("### 📂 Upload a CSV file with a text column")
    uploaded = st.file_uploader("Choose CSV file", type=["csv"])

    if uploaded:
        df_raw = pd.read_csv(uploaded)
        st.markdown("#### Preview of uploaded file")
        st.dataframe(df_raw.head(), use_container_width=True)

        text_col = st.selectbox("Select the text column", df_raw.columns.tolist())

        if st.button("🔍 Analyze CSV"):
            df_raw  = df_raw.dropna(subset=[text_col])
            results = [analyze(str(t)) for t in df_raw[text_col]]
            res_df  = pd.DataFrame(results)[["text", "label", "polarity", "subjectivity"]]
            res_df.columns = ["Text", "Sentiment", "Polarity", "Subjectivity"]

            st.markdown("---")
            st.markdown("### 📊 Results")
            st.dataframe(res_df, use_container_width=True)

            counts = res_df["Sentiment"].value_counts().reset_index()
            counts.columns = ["Sentiment", "Count"]

            bar2 = go.Figure(go.Bar(
                x=counts["Sentiment"],
                y=counts["Count"],
                marker_color=["#00ff88", "#ff4444", "#aaaaff"][:len(counts)],
                text=counts["Count"],
                textposition="auto"
            ))
            bar2.update_layout(
                title="Sentiment Distribution",
                paper_bgcolor="#0d0d1a",
                plot_bgcolor="#16213e",
                font=dict(color="#e0e0e0"),
                height=350
            )
            st.plotly_chart(bar2, use_container_width=True)

            csv_out = res_df.to_csv(index=False).encode("utf-8")
            st.download_button(
                label="⬇️ Download Results as CSV",
                data=csv_out,
                file_name=f"sentiment_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv"
            )

st.markdown("---")
st.markdown(
    f"<p style='text-align:center; color:#555;'>Built with Python & Streamlit | {datetime.now().strftime('%d %b %Y')}</p>",
    unsafe_allow_html=True
)