import streamlit as st
from services.analyzer import analyze_report
from services.mock_data import SAMPLE_ISSUES
from services.search_service import search_related_issues
from services.ai_service import generate_ai_analysis

st.set_page_config(page_title="BugBuddy | Issue Assistant", page_icon="🐞", layout="wide")

st.markdown("""
<style>
.main .block-container {max-width: 1100px; padding-top: 2rem;}
.hero {padding: 1.4rem 1.6rem; border-radius: 18px; background: linear-gradient(120deg,#172554,#1d4ed8); color: white; margin-bottom: 1rem;}
.hero h1 {color:white; margin:0 0 .3rem 0;}
.hero p {color:#dbeafe; margin:0;}
.small-note {color: #64748b; font-size: .88rem;}
.result-card {padding: 1rem; border: 1px solid rgba(128,128,128,.25); border-radius: 12px;}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
<h1>🐞 BugBuddy</h1>
<p>Your lightweight assistant for clearer bug reports and faster open-source maintenance.</p>
</div>
""", unsafe_allow_html=True)

with st.sidebar:
    st.header("⚙️ Project settings")
    mode = st.radio("Analysis mode", ["Mock (free, works offline)", "Use real APIs if configured"], index=0)
    st.caption("Mock mode uses local sample issues and deterministic demo analysis. No API calls or charges.")
    st.divider()
    st.markdown("**Integrations**")
    st.write("🧠 Nebius: optional AI analysis")
    st.write("🔎 Tavily: optional related-web search")
    st.caption("API keys are read from environment variables or Streamlit secrets. Never paste keys into this app or GitHub.")
    st.divider()
    st.markdown("[Project README](https://github.com/)")

st.subheader("1. Submit a bug report")
with st.form("bug_form"):
    title = st.text_input("Short title", placeholder="e.g. Login button does not respond")
    description = st.text_area(
        "What happened?",
        height=150,
        placeholder="Describe what you expected, what actually happened, steps to reproduce, and any error message..."
    )
    environment = st.text_input("Environment (optional)", placeholder="e.g. Windows 11, Chrome 131, app version 2.4")
    submitted = st.form_submit_button("🔍 Analyse bug report", type="primary", use_container_width=True)

if submitted:
    if len(title.strip()) < 5 or len(description.strip()) < 15:
        st.error("Please provide a title (at least 5 characters) and a description (at least 15 characters).")
    else:
        with st.spinner("Analysing the report..."):
            local = analyze_report(title, description, environment, SAMPLE_ISSUES)
            related = search_related_issues(title, description, SAMPLE_ISSUES)
            ai_result = None
            search_result = None
            if mode == "Use real APIs if configured":
                from services.ai_service import try_nebius
                from services.search_service import try_tavily
                ai_result = try_nebius(title, description, environment, related)
                search_result = try_tavily(title, description)
            st.session_state["last_result"] = {
                "title": title, "description": description, "environment": environment,
                "local": local, "related": related, "ai": ai_result, "web": search_result,
                "mode": mode
            }

if "last_result" in st.session_state:
    r = st.session_state["last_result"]
    st.divider()
    st.subheader("2. Analysis results")
    if r["mode"].startswith("Mock"):
        st.info("Demo mode: results below are generated locally. They are not live Nebius or Tavily results.")
    else:
        if r["ai"] is None:
            st.warning("Nebius was not used: no working API key/configuration was found, or the request failed. Showing local fallback analysis.")
        if r["web"] is None:
            st.warning("Tavily was not used: no working API key/configuration was found, or the request failed. Showing local sample matches.")

    local = r["local"]
    c1, c2, c3 = st.columns(3)
    c1.metric("Suggested priority", local["priority"])
    c2.metric("Missing details", len(local["missing"]))
    c3.metric("Similar sample issues", len(r["related"]))

    left, right = st.columns(2)
    with left:
        st.markdown("#### Problem summary")
        st.write(local["summary"])
        st.markdown("#### Possible causes")
        for item in local["causes"]:
            st.write("• " + item)
        st.markdown("#### Suggested next steps")
        for item in local["suggestions"]:
            st.write("• " + item)
    with right:
        st.markdown("#### Details to add")
        if local["missing"]:
            for item in local["missing"]:
                st.write("⚠️ " + item)
        else:
            st.success("The report includes the basic details checked by BugBuddy.")
        st.markdown("#### Suggested labels")
        st.write(", ".join(local["labels"]))

    st.markdown("#### Similar issues in the local demo dataset")
    if r["related"]:
        for issue in r["related"]:
            with st.container(border=True):
                st.markdown(f"**#{issue['id']} — {issue['title']}**")
                st.caption(f"Similarity: {issue['similarity']}% · Priority: {issue['priority']}")
                st.write(issue["description"])
    else:
        st.write("No close matches found in the sample dataset.")

    if r["web"]:
        st.markdown("#### Tavily web search results")
        for item in r["web"]:
            st.markdown(f"- [{item.get('title','Search result')}]({item.get('url','#')})")
            st.caption(item.get("content", "")[:350])
    if r["ai"]:
        st.markdown("#### Nebius AI response")
        st.write(r["ai"])

    st.download_button(
        "⬇️ Download analysis as text",
        data=(
            f"BUGBUDDY ANALYSIS\nTitle: {r['title']}\n\n"
            f"Summary: {local['summary']}\nPriority: {local['priority']}\n"
            f"Missing: {', '.join(local['missing'])}\n"
            f"Suggestions: {'; '.join(local['suggestions'])}\n"
        ),
        file_name="bugbuddy_analysis.txt",
        mime="text/plain"
    )

st.divider()
st.subheader("3. Sample issue library")
st.caption("These are fictional local examples used for the offline demo—not live GitHub issues.")
for issue in SAMPLE_ISSUES:
    with st.expander(f"#{issue['id']} · {issue['title']}"):
        st.write(issue["description"])
        st.caption(f"Priority: {issue['priority']}")

st.caption("BugBuddy prototype · Mock mode is fully local. Real integrations are optional and require valid API access.")
