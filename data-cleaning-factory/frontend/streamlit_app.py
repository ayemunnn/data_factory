from io import BytesIO
import os
from urllib.parse import urljoin

import pandas as pd
import requests
import streamlit as st


st.set_page_config(page_title="Data Cleaning Factory", layout="wide")

DEFAULT_API_BASE_URL = "http://localhost:8000"
API_BASE_URL = os.getenv("API_BASE_URL", DEFAULT_API_BASE_URL).rstrip("/")

st.title("Data Cleaning Factory")
st.caption("Local CSV profiling, safe rule-based cleaning, validation, and reproducible exports.")
st.markdown(
    "Turn a messy CSV into a cleaner dataset with an explainable plan. The MVP uses deterministic agents and "
    "predefined pandas transformations only, so it stays safe and demo-ready without API keys."
)

with st.sidebar:
    st.header("Factory Run")
    st.write("1. Upload a CSV")
    st.write("2. Profile quality issues")
    st.write("3. Run the cleaning workflow")
    st.write("4. Download the outputs")
    st.caption(f"Backend: {API_BASE_URL}")

uploaded_file = st.file_uploader("Upload a CSV dataset", type=["csv"], help="Try sample_data/messy_customers.csv")


def post_file(endpoint: str, file_obj):
    file_obj.seek(0)
    response = requests.post(
        urljoin(f"{API_BASE_URL}/", endpoint.lstrip("/")),
        files={"file": (file_obj.name, file_obj.getvalue(), "text/csv")},
        timeout=120,
    )
    response.raise_for_status()
    return response.json()


def download_output(path: str) -> bytes:
    response = requests.get(urljoin(f"{API_BASE_URL}/", path.lstrip("/")), timeout=120)
    response.raise_for_status()
    return response.content


if uploaded_file:
    preview_bytes = uploaded_file.getvalue()
    try:
        preview_df = pd.read_csv(BytesIO(preview_bytes))
        st.subheader("Dataset Preview")
        st.caption(f"{uploaded_file.name} - showing the first 25 rows")
        st.dataframe(preview_df.head(25), use_container_width=True)
    except Exception as exc:
        st.error(f"Could not preview CSV: {exc}")
        st.stop()

    col1, col2 = st.columns(2)
    with col1:
        profile_clicked = st.button("Profile Dataset", use_container_width=True)
    with col2:
        clean_clicked = st.button("Run Cleaning Factory", type="primary", use_container_width=True)

    if profile_clicked:
        with st.spinner("Profiling dataset..."):
            try:
                profile = post_file("/profile", uploaded_file)
                st.session_state["profile"] = profile
            except requests.HTTPError as exc:
                st.error(exc.response.text)
            except Exception as exc:
                st.error(f"Profiling failed: {exc}")

    if "profile" in st.session_state:
        profile = st.session_state["profile"]
        st.subheader("Profile Summary")
        metrics = st.columns(4)
        metrics[0].metric("Rows", profile["row_count"])
        metrics[1].metric("Columns", profile["column_count"])
        metrics[2].metric("Duplicates", profile["duplicate_rows_count"])
        metrics[3].metric("Quality Score", profile["quality_score"])

        with st.expander("Detailed Profile", expanded=False):
            st.json(profile)

    if clean_clicked:
        with st.spinner("Running cleaning workflow..."):
            try:
                result = post_file("/clean", uploaded_file)
                st.session_state["clean_result"] = result
            except requests.HTTPError as exc:
                st.error(exc.response.text)
            except Exception as exc:
                st.error(f"Cleaning failed: {exc}")

    if "clean_result" in st.session_state:
        result = st.session_state["clean_result"]
        st.subheader("Cleaning Factory Results")
        before, after, status = st.columns(3)
        before.metric("Quality Before", result["quality_score_before"])
        after.metric(
            "Quality After",
            result["quality_score_after"],
            delta=result["quality_score_after"] - result["quality_score_before"],
        )
        status.metric("Validation", result["validation_summary"]["status"].title())

        with st.expander("Explainable Cleaning Plan", expanded=True):
            for index, step in enumerate(result["cleaning_plan"], start=1):
                st.markdown(f"**{index}. {step['action']}**")
                st.caption(f"Risk level: {step['risk_level']}")
                st.write(step["reason"])
                if step["target_columns"]:
                    st.caption("Columns: " + ", ".join(step["target_columns"]))

        st.subheader("Validation Report")
        st.write(result["validation_summary"]["summary"])
        if result["validation_summary"]["warnings"]:
            for warning in result["validation_summary"]["warnings"]:
                st.warning(warning)
        with st.expander("Validation Checks", expanded=False):
            st.json(result["validation_summary"]["checks"])

        st.subheader("Report")
        report = result["report"]
        st.markdown(f"### {report['title']}")
        st.write("**Issues detected:** " + (", ".join(report["issues_detected"]) or "None detected"))
        st.write("**Recommended follow-up:**")
        for recommendation in report["recommendations"]:
            st.write(f"- {recommendation}")
        st.write("**Portfolio-ready summary:**")
        st.write(report["portfolio_summary"])

        st.subheader("Download Outputs")
        paths = result["output_file_paths"]
        try:
            st.download_button(
                "Download cleaned CSV",
                data=download_output(paths["cleaned_csv"]),
                file_name=paths["cleaned_csv"].split("/")[-1],
                mime="text/csv",
                use_container_width=True,
            )
            st.download_button(
                "Download JSON report",
                data=download_output(paths["json_report"]),
                file_name=paths["json_report"].split("/")[-1],
                mime="application/json",
                use_container_width=True,
            )
            st.download_button(
                "Download Python cleaning script",
                data=download_output(paths["python_script"]),
                file_name=paths["python_script"].split("/")[-1],
                mime="text/x-python",
                use_container_width=True,
            )
        except Exception as exc:
            st.error(f"Could not prepare downloads: {exc}")
else:
    st.info("Upload a CSV file to begin. For a quick demo, use sample_data/messy_customers.csv.")
