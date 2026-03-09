import streamlit as st
import pandas as pd
import os
from datetime import date, datetime

TASK_FILE = "tasks.csv"
USER_FILE = "users.csv"

# ---------------- Page Config ----------------
st.set_page_config(
    page_title="TaskFlow",
    page_icon="🗒️",
    layout="wide"
)

# ---------------- Custom Styling ----------------
st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #fff7ed 0%, #ecfeff 45%, #eff6ff 100%);
}

.main-title {
    color: #1e3a8a;
    font-size: 46px;
    font-weight: 800;
    text-align: center;
    margin-bottom: 0.2rem;
}

.subtitle {
    color: #475569;
    font-size: 18px;
    text-align: center;
    margin-bottom: 1.5rem;
}

.section-title {
    color: #0f766e;
    font-size: 28px;
    font-weight: 700;
    margin-top: 20px;
    margin-bottom: 12px;
}

.auth-card {
    background: rgba(255,255,255,0.92);
    border: 1px solid #bfdbfe;
    border-radius: 24px;
    padding: 28px;
    box-shadow: 0 8px 24px rgba(30, 64, 175, 0.08);
    max-width: 760px;
    margin: 0 auto;
}

[data-testid="stMetric"] {
    background: rgba(255,255,255,0.95);
    border: 1px solid #c7d2fe;
    padding: 18px;
    border-radius: 18px;
    box-shadow: 0 6px 18px rgba(15, 23, 42, 0.06);
}

.stTextInput > div > div > input,
.stDateInput input,
.stSelectbox > div > div {
    background-color: rgba(255,255,255,0.98) !important;
    border-radius: 12px !important;
}

.stButton > button {
    background: linear-gradient(90deg, #fdba74, #93c5fd);
    color: #0f172a;
    border: none;
    border-radius: 12px;
    padding: 0.65rem 1rem;
    font-weight: 700;
}

.stButton > button:hover {
    background: linear-gradient(90deg, #fb923c, #60a5fa);
    color: #0f172a;
}

section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #fef3c7 0%, #dbeafe 100%);
}

.stProgress > div > div > div > div {
    background: linear-gradient(90deg, #f59e0b, #3b82f6);
}

.task-note {
    background: rgba(255,255,255,0.92);
    border: 1px solid #fde68a;
    border-radius: 18px;
    padding: 14px;
    margin-bottom: 10px;
    box-shadow: 0 4px 10px rgba(0,0,0,0.04);
}

.small-text {
    color: #64748b;
    font-size: 14px;
}
</style>
""", unsafe_allow_html=True)

# ---------------- Session State ----------------
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "user_name" not in st.session_state:
    st.session_state.user_name = ""

if "user_email" not in st.session_state:
    st.session_state.user_email = ""

# ---------------- File Helpers ----------------
def ensure_files():
    if not os.path.exists(USER_FILE):
        pd.DataFrame(columns=["Name", "Email", "Password"]).to_csv(USER_FILE, index=False)

    if not os.path.exists(TASK_FILE):
        pd.DataFrame(columns=["Email", "Task", "Priority", "DueDate", "Status"]).to_csv(TASK_FILE, index=False)

def load_users():
    ensure_files()
    return pd.read_csv(USER_FILE)

def save_users(df):
    df.to_csv(USER_FILE, index=False)

def load_tasks():
    ensure_files()
    df = pd.read_csv(TASK_FILE)
    required_cols = ["Email", "Task", "Priority", "DueDate", "Status"]
    for col in required_cols:
        if col not in df.columns:
            df[col] = ""
    return df

def save_tasks(df):
    df.to_csv(TASK_FILE, index=False)

# ---------------- UI Helpers ----------------
def priority_label(priority):
    if priority == "High":
        return "🔴 High"
    elif priority == "Medium":
        return "🟠 Medium"
    return "🟢 Low"

def status_label(status):
    if status == "Completed":
        return "✅ Completed"
    return "⏳ Pending"

def task_icon(priority):
    if priority == "High":
        return "📌"
    elif priority == "Medium":
        return "🗂️"
    return "📝"

def is_overdue(due_date_str, status):
    if status == "Completed":
        return False
    try:
        due = datetime.strptime(str(due_date_str), "%Y-%m-%d").date()
        return due < date.today()
    except Exception:
        return False

# ---------------- Authentication ----------------
def signup_user(name, email, password):
    users_df = load_users()

    if users_df["Email"].astype(str).str.lower().eq(email.lower()).any():
        return False, "An account with this email already exists."

    new_user = pd.DataFrame([{
        "Name": name.strip(),
        "Email": email.strip().lower(),
        "Password": password
    }])

    users_df = pd.concat([users_df, new_user], ignore_index=True)
    save_users(users_df)
    return True, "Account created successfully. Please sign in."

def signin_user(email, password):
    users_df = load_users()

    match = users_df[
        (users_df["Email"].astype(str).str.lower() == email.lower()) &
        (users_df["Password"].astype(str) == password)
    ]

    if not match.empty:
        user = match.iloc[0]
        st.session_state.logged_in = True
        st.session_state.user_name = str(user["Name"])
        st.session_state.user_email = str(user["Email"])
        return True
    return False

def auth_page():
    st.markdown("<h1 class='main-title'>🗒️ TaskFlow</h1>", unsafe_allow_html=True)
    st.markdown("<p class='subtitle'>Organize your notes, tasks, and deadlines in one place</p>", unsafe_allow_html=True)

    tab1, tab2 = st.tabs(["🔐 Sign In", "✨ Sign Up"])

    with tab1:
        st.markdown("<div class='auth-card'>", unsafe_allow_html=True)
        st.subheader("Sign In")
        signin_email = st.text_input("Email", key="signin_email")
        signin_password = st.text_input("Password", type="password", key="signin_password")

        c1, c2 = st.columns(2)

        with c1:
            if st.button("Sign In", use_container_width=True):
                if signin_user(signin_email, signin_password):
                    st.success("Signed in successfully!")
                    st.rerun()
                else:
                    st.error("Invalid email or password.")

        with c2:
            if st.button("Forgot Password", use_container_width=True):
                st.info("For this demo project, use Sign Up to create a new account.")

        st.markdown("</div>", unsafe_allow_html=True)

    with tab2:
        st.markdown("<div class='auth-card'>", unsafe_allow_html=True)
        st.subheader("Create Account")
        signup_name = st.text_input("Name", key="signup_name")
        signup_email = st.text_input("Email", key="signup_email")
        signup_password = st.text_input("Create Password", type="password", key="signup_password")

        if st.button("Sign Up", use_container_width=True):
            if not signup_name.strip() or not signup_email.strip() or not signup_password.strip():
                st.warning("Please fill all fields.")
            else:
                ok, msg = signup_user(signup_name, signup_email, signup_password)
                if ok:
                    st.success(msg)
                else:
                    st.error(msg)

        st.markdown("</div>", unsafe_allow_html=True)

# ---------------- Main App ----------------
def main_app():
    all_tasks = load_tasks()
    user_email = st.session_state.user_email

    df = all_tasks[all_tasks["Email"].astype(str).str.lower() == user_email.lower()].copy()
    df = df.reset_index(drop=True)

    top1, top2 = st.columns([8, 1])

    with top1:
        st.markdown("<h1 class='main-title' style='text-align:left;'>🗒️ TaskFlow</h1>", unsafe_allow_html=True)
        st.markdown(
            f"<p class='subtitle' style='text-align:left;'>Hello, <b>{st.session_state.user_name}</b> 👋 Keep your tasks organized and your deadlines on track.</p>",
            unsafe_allow_html=True
        )

    with top2:
        st.write("")
        st.write("")
        if st.button("Logout"):
            st.session_state.logged_in = False
            st.session_state.user_name = ""
            st.session_state.user_email = ""
            st.rerun()

    # Sidebar add task
    st.sidebar.header("➕ Add New Note Task")
    task_name = st.sidebar.text_input("Task Name")
    priority = st.sidebar.selectbox("Priority", ["High", "Medium", "Low"])
    due_date = st.sidebar.date_input("Due Date", value=date.today())

    if st.sidebar.button("Add Task"):
        if task_name.strip() == "":
            st.sidebar.warning("Please enter a task name.")
        else:
            new_task = pd.DataFrame([{
                "Email": user_email,
                "Task": task_name.strip(),
                "Priority": priority,
                "DueDate": due_date.strftime("%Y-%m-%d"),
                "Status": "Pending"
            }])

            all_tasks = pd.concat([all_tasks, new_task], ignore_index=True)
            save_tasks(all_tasks)
            st.sidebar.success("Task added successfully!")
            st.rerun()

    # Metrics
    total_tasks = len(df)
    completed_tasks = len(df[df["Status"] == "Completed"])
    pending_tasks = len(df[df["Status"] == "Pending"])
    overdue_tasks = len(df[df.apply(lambda row: is_overdue(row["DueDate"], row["Status"]), axis=1)]) if not df.empty else 0

    completion_rate = completed_tasks / total_tasks if total_tasks > 0 else 0

    m1, m2, m3, m4 = st.columns(4)
    with m1:
        st.metric("Total Tasks", total_tasks)
    with m2:
        st.metric("Completed", completed_tasks)
    with m3:
        st.metric("Pending", pending_tasks)
    with m4:
        st.metric("Overdue", overdue_tasks)

    st.progress(completion_rate)
    st.write(f"**Progress:** {completion_rate * 100:.0f}% completed")

    st.markdown("---")

    # Filters
    st.markdown("<div class='section-title'>🔎 Search & Filter</div>", unsafe_allow_html=True)

    f1, f2, f3 = st.columns(3)
    with f1:
        search_term = st.text_input("Search by task name")
    with f2:
        filter_status = st.selectbox("Filter by status", ["All", "Pending", "Completed"])
    with f3:
        filter_priority = st.selectbox("Filter by priority", ["All", "High", "Medium", "Low"])

    filtered_df = df.copy()

    if search_term:
        filtered_df = filtered_df[filtered_df["Task"].str.contains(search_term, case=False, na=False)]

    if filter_status != "All":
        filtered_df = filtered_df[filtered_df["Status"] == filter_status]

    if filter_priority != "All":
        filtered_df = filtered_df[filtered_df["Priority"] == filter_priority]

    st.markdown("---")

    # Task list
    st.markdown("<div class='section-title'>📒 My Tasks</div>", unsafe_allow_html=True)

    if filtered_df.empty:
        st.info("No tasks found. Add a new one from the sidebar.")
    else:
        for i, row in filtered_df.iterrows():
            overdue_flag = is_overdue(row["DueDate"], row["Status"])

            with st.container(border=True):
                c1, c2, c3, c4, c5 = st.columns([3, 1.3, 1.5, 1.3, 1.7])

                with c1:
                    st.write(f"**{task_icon(row['Priority'])} {row['Task']}**")
                    if overdue_flag:
                        st.error("Overdue task")

                with c2:
                    st.write(priority_label(row["Priority"]))

                with c3:
                    st.write(f"📅 {row['DueDate']}")

                with c4:
                    st.write(status_label(row["Status"]))

                with c5:
                    if row["Status"] == "Pending":
                        if st.button("Mark Complete", key=f"complete_{i}"):
                            all_tasks = load_tasks()
                            original_index = all_tasks[
                                (all_tasks["Email"].astype(str).str.lower() == user_email.lower()) &
                                (all_tasks["Task"] == row["Task"]) &
                                (all_tasks["Priority"] == row["Priority"]) &
                                (all_tasks["DueDate"] == row["DueDate"]) &
                                (all_tasks["Status"] == row["Status"])
                            ].index
                            if len(original_index) > 0:
                                all_tasks.at[original_index[0], "Status"] = "Completed"
                                save_tasks(all_tasks)
                                st.rerun()
                    else:
                        st.success("Done")

                d1, d2 = st.columns([1, 6])
                with d1:
                    if st.button("Delete", key=f"delete_{i}"):
                        all_tasks = load_tasks()
                        original_index = all_tasks[
                            (all_tasks["Email"].astype(str).str.lower() == user_email.lower()) &
                            (all_tasks["Task"] == row["Task"]) &
                            (all_tasks["Priority"] == row["Priority"]) &
                            (all_tasks["DueDate"] == row["DueDate"]) &
                            (all_tasks["Status"] == row["Status"])
                        ].index
                        if len(original_index) > 0:
                            all_tasks = all_tasks.drop(original_index[0]).reset_index(drop=True)
                            save_tasks(all_tasks)
                            st.rerun()

    st.markdown("---")

    # Table
    st.markdown("<div class='section-title'>📊 Tasks Table</div>", unsafe_allow_html=True)

    display_df = filtered_df.copy()
    if not display_df.empty:
        display_df["Priority"] = display_df["Priority"].apply(priority_label)
        display_df["Status"] = display_df["Status"].apply(status_label)

    if not display_df.empty:
        st.dataframe(display_df[["Task", "Priority", "DueDate", "Status"]], use_container_width=True)
    else:
        st.dataframe(pd.DataFrame(columns=["Task", "Priority", "DueDate", "Status"]), use_container_width=True)

    st.markdown("---")
    st.caption("Built with Python, Streamlit, and Pandas")

# ---------------- Run ----------------
ensure_files()

if not st.session_state.logged_in:
    auth_page()
else:
    main_app()