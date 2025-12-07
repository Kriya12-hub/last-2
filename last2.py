import streamlit as st
import pandas as pd

# ------------------------------------------------
# Page Setup
# ------------------------------------------------
st.set_page_config(
    page_title="Budget Analysis",
    layout="wide",
    page_icon="📊"
)

# ------------------------------------------------
# Custom CSS (Professional Theme + Chatbot UI)
# ------------------------------------------------
st.markdown("""
<style>
    * { font-family: 'Inter', sans-serif; }
    .app-title {
        font-size: 44px;
        font-weight: 900;
        color: #0F172A;
    }
    .section-title {
        font-size: 28px;
        font-weight: 700;
        margin-top: 24px;
        color: #1E3A8A;
    }
    .card {
        background-color: white;
        padding: 18px;
        border-radius: 12px;
        box-shadow: 0px 3px 12px rgba(0,0,0,0.07);
    }
    /* Chatbot Button */
    #chatbot-btn {
        position: fixed;
        bottom: 25px;
        right: 25px;
        width: 60px;
        height: 60px;
        background-color: #0EA5A4;
        border-radius: 50%;
        color: white;
        font-size: 30px;
        text-align: center;
        cursor: pointer;
        line-height: 60px;
        box-shadow: 0px 4px 10px rgba(0,0,0,0.25);
        z-index: 1000;
    }
    /* Chat Window */
    #chat-window {
        position: fixed;
        bottom: 100px;
        right: 25px;
        width: 320px;
        height: 400px;
        background: white;
        border-radius: 12px;
        box-shadow: 0px 4px 12px rgba(0,0,0,0.25);
        padding: 12px;
        display: none;
        z-index: 1001;
    }
    #chat-inner {
        height: 300px;
        overflow-y: auto;
        padding: 6px;
        border-bottom: 1px solid #eee;
    }
    .bot-msg {
        padding: 10px;
        background: #E0F7F6;
        border-radius: 8px;
        margin: 6px 0;
        width: fit-content;
        max-width: 85%;
    }
    .user-msg {
        padding: 10px;
        background: #DCF5FF;
        border-radius: 8px;
        margin: 6px 0;
        width: fit-content;
        margin-left: auto;
        max-width: 85%;
    }
</style>

<!-- Chatbot Floating Icon -->
<div id="chatbot-btn">💬</div>

<!-- Chatbot Window -->
<div id="chat-window">
    <div id="chat-inner">
        <div class="bot-msg">Welcome to Budget Analysis, I am <b>Kriya</b> 😊<br>How can I help you today?</div>
    </div>

    <input id="user-input" placeholder="Type your message..." style="width:100%;padding:6px;border-radius:8px;border:1px solid #ccc;margin-top:6px;">
</div>

<script>
    const btn = document.getElementById("chatbot-btn");
    const win = document.getElementById("chat-window");
    btn.onclick = () => {
        if (win.style.display === "none") win.style.display = "block";
        else win.style.display = "none";
    };

    const input = document.getElementById("user-input");
    const chatInner = document.getElementById("chat-inner");

    input.addEventListener("keypress", function(e) {
        if (e.key === "Enter") {
            let userText = input.value.trim();
            if (userText === "") return;

            chatInner.innerHTML += `<div class='user-msg'>${userText}</div>`;
            input.value = "";

            // Simple AI-like response
            let botReply = "Thanks for your question! I will help you with budget insights.";
            if (userText.toLowerCase().includes("predict")) botReply = "Prediction is based on budget trends. Check the Future Prediction section.";
            if (userText.toLowerCase().includes("hello")) botReply = "Hello! How can I assist you in analyzing the budget?";
            if (userText.toLowerCase().includes("department")) botReply = "You can explore department-wise details in the Insights and Charts sections.";

            setTimeout(() => {
                chatInner.innerHTML += `<div class='bot-msg'>${botReply}</div>`;
                chatInner.scrollTop = chatInner.scrollHeight;
            }, 600);
        }
    });
</script>
""", unsafe_allow_html=True)

# ------------------------------------------------
# Sidebar Navigation
# ------------------------------------------------
st.sidebar.title("📑 Menu")
page = st.sidebar.radio("Navigate", [
    "Home",
    "Data Overview",
    "Insights",
    "Charts",
    "Future Prediction"
])

# File upload visible regardless of section
uploaded = st.sidebar.file_uploader("📤 Upload CSV File", type=["csv"])

# Safely load data
if uploaded:
    try:
        df = pd.read_csv(uploaded)
    except:
        df = pd.DataFrame()
else:
    df = pd.DataFrame()

# Identify a department-like column (fallback if missing)
dept_col = None
for c in df.columns:
    if c.lower() in ["department", "dept", "sector", "category"]:
        dept_col = c
        break

if dept_col is None and not df.empty:
    df["Department"] = [f"Dept {i+1}" for i in range(len(df))]
    dept_col = "Department"

# Identify numeric columns
num_cols = df.select_dtypes(include=["float", "int"]).columns.tolist()
if len(num_cols) == 0 and not df.empty:
    # create fallback numeric column
    df["Value"] = range(1, len(df)+1)
    num_cols = ["Value"]

# ------------------------------------------------
# 1️⃣ Home Page
# ------------------------------------------------
if page == "Home":
    st.markdown("<div class='app-title'>BUDGET ANALYSIS</div>", unsafe_allow_html=True)
    st.write("Welcome to the ultimate flexible budget dashboard. Upload your data to begin.")

    st.info("Use the sidebar to upload your CSV file and navigate across sections.")

# ------------------------------------------------
# 2️⃣ Data Overview
# ------------------------------------------------
elif page == "Data Overview":
    st.markdown("<div class='section-title'>📄 Data Overview</div>", unsafe_allow_html=True)

    if df.empty:
        st.warning("Upload a CSV file to view the data.")
    else:
        st.dataframe(df, use_container_width=True)

        try:
            st.write("### Summary Statistics")
            st.dataframe(df.describe())
        except:
            st.info("Not enough numeric data for summary.")

# ------------------------------------------------
# 3️⃣ Insights
# ------------------------------------------------
elif page == "Insights":
    st.markdown("<div class='section-title'>💡 Insights</div>", unsafe_allow_html=True)

    if df.empty:
        st.warning("Upload a CSV file to generate insights.")
    else:
        totals = df[num_cols].sum().sum()
        st.success(f"Total budget across all departments: **{totals:,.2f}**")

        try:
            dept_totals = df.groupby(dept_col)[num_cols].sum().sum(axis=1)
            st.write("### Highest Budget Department")
            st.info(f"**{dept_totals.idxmax()}** has the highest allocation.")
        except:
            st.info("Couldn't compute department insights.")

# ------------------------------------------------
# 4️⃣ Charts
# ------------------------------------------------
elif page == "Charts":
    st.markdown("<div class='section-title'>📊 Charts</div>", unsafe_allow_html=True)

    if df.empty:
        st.warning("Upload a CSV file to view charts.")
    else:
        dept_choice = st.selectbox("Choose Department", df[dept_col].unique())
        row = df[df[dept_col] == dept_choice].iloc[0]

        # Build chart data
        chart_df = pd.DataFrame({
            "Metric": num_cols,
            "Value": row[num_cols].astype(float).values
        }).set_index("Metric")

        st.write(f"### Budget for **{dept_choice}**")
        st.line_chart(chart_df)
        st.bar_chart(chart_df)

# ------------------------------------------------
# 5️⃣ Future Prediction
# ------------------------------------------------
elif page == "Future Prediction":
    st.markdown("<div class='section-title'>🔮 Future Budget Prediction</div>", unsafe_allow_html=True)

    if df.empty:
        st.warning("Upload a CSV file to predict future budget.")
    else:
        dept_choice = st.selectbox("Select department to forecast", df[dept_col].unique())
        row = df[df[dept_col] == dept_choice].iloc[0]

        vals = row[num_cols].astype(float).values

        if len(vals) >= 2:
            growth = vals[-1] - vals[-2]
            prediction = vals[-1] + growth
            st.success(f"Next estimated budget for **{dept_choice}**: **{prediction:,.2f}**")
        else:
            st.info("Not enough numeric data to forecast.")

st.markdown("---")
st.caption("This dashboard adjusts automatically even if your dataset is incomplete or unformatted.")
