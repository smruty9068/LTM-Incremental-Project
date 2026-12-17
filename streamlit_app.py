"""Browser workbench for the KnowledgeHub claims API."""

from __future__ import annotations

import os
import re
from uuid import uuid4

import pandas as pd
import requests
import streamlit as st


# ---------------------------------------------------------
# PAGE CONFIGURATION
# ---------------------------------------------------------

st.set_page_config(
    page_title="KnowledgeHub | Northstar Assurance",
    page_icon="⌂",
    layout="wide",
)

st.title("KnowledgeHub | Northstar Assurance")

st.caption(
    "Motor Claims Resolution Assistant | "
    "Policy-grounded answers and preliminary claim review"
)


# ---------------------------------------------------------
# HELPER FUNCTIONS
# ---------------------------------------------------------

def format_field_name(name: str) -> str:
    return str(name).replace("_", " ").title()


def format_value(value):
    if value is None:
        return "Not available"

    if isinstance(value, bool):
        return "Yes" if value else "No"

    if isinstance(value, dict):
        return ", ".join(
            f"{format_field_name(k)}: {format_value(v)}"
            for k, v in value.items()
        ) or "None"

    if isinstance(value, list):
        return ", ".join(
            format_value(v) for v in value
        ) or "None"

    return str(value)


def show_details(data, title=None):
    if title:
        st.markdown(f"#### {title}")

    if not isinstance(data, dict):
        st.write(data)
        return

    rows = [
        {
            "Field": format_field_name(key),
            "Details": format_value(value),
        }
        for key, value in data.items()
    ]

    if rows:
        st.dataframe(
            pd.DataFrame(rows),
            width="stretch",
            hide_index=True,
        )
    else:
        st.info("No details available.")


def show_list_table(items, title):
    st.markdown(f"#### {title}")

    if not items:
        st.info("No records available.")
        return

    if all(isinstance(item, dict) for item in items):
        df = pd.DataFrame(items)

        for col in df.columns:
            df[col] = df[col].apply(format_value)

        df.columns = [
            format_field_name(col)
            for col in df.columns
        ]
    else:
        df = pd.DataFrame({
            "Details": [
                format_value(item) for item in items
            ]
        })

    st.dataframe(
        df,
        width="stretch",
        hide_index=True,
    )


def show_claim_record(claim):
    if not isinstance(claim, dict):
        st.warning("Invalid claim information.")
        return

    st.markdown("### Claim Information")

    main_fields = {}
    nested_fields = {}

    for key, value in claim.items():
        if isinstance(value, (dict, list)):
            nested_fields[key] = value
        else:
            main_fields[key] = value

    show_details(main_fields)

    for key, value in nested_fields.items():
        title = format_field_name(key)

        if isinstance(value, list):
            show_list_table(value, title)
        elif isinstance(value, dict):
            show_details(value, title)


def show_assessment(assessment):
    if not isinstance(assessment, dict):
        st.warning("Invalid assessment response.")
        return

    st.markdown("### Preliminary Claim Assessment")

    paused = assessment.get("paused")

    if paused is True:
        st.warning(
            "Workflow paused. Human reviewer approval is required."
        )
    elif paused is False:
        st.success("Workflow is not paused.")

    main_fields = {}
    nested_fields = {}

    for key, value in assessment.items():
        if isinstance(value, (dict, list)):
            nested_fields[key] = value
        else:
            main_fields[key] = value

    show_details(main_fields, "Assessment Summary")

    for key, value in nested_fields.items():
        title = format_field_name(key)

        if isinstance(value, dict):
            show_details(value, title)
        elif isinstance(value, list):
            show_list_table(value, title)


def show_audit_table(events):
    st.markdown("### Audit History")

    if not events:
        st.info("No audit records found for this claim.")
        return

    if not isinstance(events, list):
        st.warning("Unexpected audit response.")
        return

    df = pd.DataFrame(events)

    preferred_columns = [
        "id",
        "timestamp",
        "actor",
        "event_type",
        "entity_id",
        "outcome",
        "request_id",
        "details",
    ]

    available_columns = [
        col for col in preferred_columns
        if col in df.columns
    ]

    if available_columns:
        df = df[available_columns].copy()

    for col in df.columns:
        df[col] = df[col].apply(format_value)

    df.columns = [
        format_field_name(col)
        for col in df.columns
    ]

    st.dataframe(
        df,
        width="stretch",
        hide_index=True,
    )

    st.caption(
        f"Total audit events displayed: {len(events)}"
    )


# ---------------------------------------------------------
# MULTI-AGENT ROUTING
# ---------------------------------------------------------

def is_claim_assessment_request(question: str) -> bool:
    """Identify claim assessment requests."""

    claim_match = re.search(
        r"\bCLM-\d+(?:-\d+)*\b",
        question,
        flags=re.IGNORECASE,
    )

    keywords = [
        "assess",
        "assessment",
        "coverage",
        "covered",
        "evidence",
        "payout",
        "claim details",
        "claim status",
        "missing documents",
        "calculate",
    ]

    has_intent = any(
        keyword in question.lower()
        for keyword in keywords
    )

    return bool(claim_match and has_intent)


def format_multi_agent_answer(response):
    """Convert multi-agent JSON into a readable response."""

    assessment = response.get("answer", {})

    if not isinstance(assessment, dict):
        return str(assessment)

    claim_id = assessment.get("claim_id", "Not available")
    policy_id = assessment.get("policy_id", "Not available")

    covered = format_value(
        assessment.get("is_covered")
    )

    payout = assessment.get("recommended_payout")

    try:
        payout_text = f"₹{float(payout):,.2f}"
    except (TypeError, ValueError):
        payout_text = "Not available"

    human_review = format_value(
        assessment.get("requires_human_review")
    )

    route = assessment.get("route", "Not available")
    rationale = assessment.get(
        "rationale",
        "No explanation available.",
    )

    agents = response.get("agents_used", [])
    agent_text = ", ".join(agents) if agents else "Not available"

    answer = (
        "### Multi-Agent Claim Assessment\n\n"
        f"**Claim ID:** {claim_id}\n\n"
        f"**Policy ID:** {policy_id}\n\n"
        f"**Policy Covered:** {covered}\n\n"
        f"**Recommended Payout:** {payout_text}\n\n"
        f"**Human Review Required:** {human_review}\n\n"
        f"**Assessment Route:** {route}\n\n"
        f"**Assessment Reason:** {rationale}\n\n"
        f"**Agents Used:** {agent_text}\n\n"
    )

    citations = assessment.get("citations", [])

    if citations:
        answer += "**Supporting Sources:**\n\n"

        for citation in citations:
            answer += f"- {citation}\n"

    answer += (
        "\n*This is a preliminary assessment. "
        "Final claim decisions require the appropriate "
        "human review workflow.*"
    )

    return answer


# ---------------------------------------------------------
# SIDEBAR CONNECTION
# ---------------------------------------------------------

with st.sidebar:
    st.subheader("Connection")

    api_url = st.text_input(
        "API address",
        os.getenv(
            "KNOWLEDGEHUB_API_URL",
            "http://127.0.0.1:8001",
        ),
    ).rstrip("/")

    role_label = st.selectbox(
        "Working as",
        ["Claims officer", "Claims reviewer"],
    )

    api_role = (
        "supervisor"
        if role_label == "Claims reviewer"
        else "public"
    )

    if st.button("Check API", width="stretch"):
        try:
            response = requests.get(
                f"{api_url}/health",
                timeout=5,
            )

            response.raise_for_status()

            st.success(
                f"API ready | "
                f"{response.json().get('status', 'ok')}"
            )

        except requests.RequestException as exc:
            st.error(f"API unavailable: {exc}")

    st.divider()

    st.caption(
        "Assessments are preliminary. "
        "Final claim decisions remain with "
        "an authorized human reviewer."
    )


# ---------------------------------------------------------
# API HELPER
# ---------------------------------------------------------

def call_api(method: str, path: str, **kwargs):
    try:
        response = requests.request(
            method,
            f"{api_url}{path}",
            timeout=120,
            **kwargs,
        )

        if response.headers.get(
            "content-type", ""
        ).startswith("application/json"):
            payload = response.json()
        else:
            payload = {"message": response.text}

        if not response.ok:
            detail = (
                payload.get("detail") or payload
                if isinstance(payload, dict)
                else payload
            )

            st.error(
                f"Request failed "
                f"({response.status_code}): {detail}"
            )

            return None

        return payload

    except requests.RequestException as exc:
        st.error(
            f"Could not reach the KnowledgeHub API: {exc}"
        )
        return None


# ---------------------------------------------------------
# APPLICATION TABS
# ---------------------------------------------------------

chat_tab, claim_tab, review_tab = st.tabs([
    "Knowledge search",
    "Claim assessment",
    "Review & audit",
])


# =========================================================
# TAB 1: KNOWLEDGE SEARCH + MULTI-AGENT
# =========================================================

with chat_tab:
    st.subheader("Ask the knowledge base")

    st.write(
        "Search insurance policies, ask claim-related questions, "
        "or request a multi-agent claim assessment. "
        "Answers include supporting sources when available."
    )

    if "kh_session" not in st.session_state:
        st.session_state.kh_session = uuid4().hex

    if "kh_messages" not in st.session_state:
        st.session_state.kh_messages = []

    for entry in st.session_state.kh_messages:
        with st.chat_message(entry["role"]):
            st.markdown(entry["content"])

            for citation in entry.get("citations", []):
                st.caption(
                    f"{citation.get('source', 'Source')} "
                    f"| Page {citation.get('page', 'n/a')}"
                )

    question = st.chat_input(
        "Ask about a policy, procedure, or claim requirement"
    )

    if question:
        st.session_state.kh_messages.append({
            "role": "user",
            "content": question,
        })

        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):
            with st.spinner("🔎 Processing your request..."):

                if is_claim_assessment_request(question):
                    response = call_api(
                        "POST",
                        "/knowledge/multi-agent",
                        json={
                            "question": question,
                            "session_id": st.session_state.kh_session,
                        },
                    )

                    if response is not None:
                        response = {
                            "answer": format_multi_agent_answer(response),
                            "citations": [],
                        }

                else:
                    response = call_api(
                        "POST",
                        "/knowledge/ask",
                        json={
                            "question": question,
                            "session_id": st.session_state.kh_session,
                            "role": api_role,
                            "top_k": 5,
                        },
                    )

            if response is not None:
                answer = response.get(
                    "answer",
                    "No answer returned.",
                )

                citations = response.get("citations", [])

                st.markdown(answer)

                for citation in citations:
                    st.caption(
                        f"{citation.get('source', 'Source')} "
                        f"| Page {citation.get('page', 'n/a')}"
                    )

                st.session_state.kh_messages.append({
                    "role": "assistant",
                    "content": answer,
                    "citations": citations,
                })

                st.rerun()

    if st.button("Start a new conversation"):
        st.session_state.kh_session = uuid4().hex
        st.session_state.kh_messages = []
        st.rerun()


# =========================================================
# TAB 2: CLAIM ASSESSMENT
# =========================================================

with claim_tab:
    st.subheader("Claim Assessment Workspace")

    claim_id = st.text_input(
        "Claim reference",
        value="CLM-1004",
        max_chars=12,
    ).strip().upper()

    col1, col2 = st.columns(2)

    with col1:
        if st.button(
            "Load claim",
            type="secondary",
            width="stretch",
        ):
            response = call_api(
                "GET",
                f"/claims/{claim_id}",
            )

            if response is not None:
                st.session_state.kh_claim = response
                st.session_state.kh_assessment = None

    with col2:
        if st.button(
            "Process claim (Start HITL)",
            type="primary",
            width="stretch",
        ):
            response = call_api(
                "POST",
                f"/claims/{claim_id}/process",
            )

            if response is not None:
                st.session_state.kh_assessment = response

    if st.session_state.get("kh_claim"):
        show_claim_record(st.session_state.kh_claim)

    if st.session_state.get("kh_assessment"):
        st.divider()

        show_assessment(st.session_state.kh_assessment)

        assessment = st.session_state.kh_assessment

        if assessment.get("paused") is True:
            st.markdown("### Human-in-the-Loop Approval")

            st.warning(
                "Claim processing is paused. "
                "A human reviewer must approve or reject this claim."
            )

            if role_label == "Claims reviewer":
                col1, col2 = st.columns(2)

                with col1:
                    if st.button(
                        "✅ Approve Claim",
                        type="primary",
                        width="stretch",
                    ):
                        response = call_api(
                            "POST",
                            f"/claims/{claim_id}/approve",
                            json={"decision": "approved"},
                        )

                        if response is not None:
                            st.success("Claim approved successfully!")

                            show_details(
                                response,
                                "Approval Result",
                            )

                            st.session_state.kh_assessment = None

                with col2:
                    if st.button(
                        "❌ Reject Claim",
                        width="stretch",
                    ):
                        response = call_api(
                            "POST",
                            f"/claims/{claim_id}/approve",
                            json={"decision": "rejected"},
                        )

                        if response is not None:
                            st.error("Claim rejected.")

                            show_details(
                                response,
                                "Rejection Result",
                            )

                            st.session_state.kh_assessment = None

            else:
                st.info(
                    "Switch to 'Claims reviewer' in the sidebar "
                    "to approve or reject this claim."
                )


# =========================================================
# TAB 3: HUMAN REVIEW AND AUDIT
# =========================================================

with review_tab:
    st.subheader("Human Review & Audit")

    review_claim_id = st.text_input(
        "Case reference",
        value="CLM-1004",
        key="review_claim_id",
    ).strip().upper()

    if st.button(
        "View case audit",
        width="stretch",
    ):
        response = call_api(
            "GET",
            "/audit",
            params={"entity_id": review_claim_id},
        )

        if response is not None:
            st.session_state.kh_audit_events = response
            st.session_state.kh_audit_claim_id = review_claim_id

    if (
        "kh_audit_events" in st.session_state
        and st.session_state.get("kh_audit_claim_id")
        == review_claim_id
    ):
        show_audit_table(st.session_state.kh_audit_events)

    if role_label == "Claims reviewer":
        st.divider()

        st.markdown("### Record Reviewer Decision")

        decision = st.selectbox(
            "Decision",
            ["approved", "rejected"],
        )

        if st.button(
            "Save reviewer decision",
            type="primary",
            width="stretch",
        ):
            response = call_api(
                "POST",
                f"/claims/{review_claim_id}/approve",
                json={"decision": decision},
            )

            if response is not None:
                st.success(
                    f"Decision '{decision}' recorded."
                )

                show_details(
                    response,
                    "Reviewer Decision Result",
                )

                audit_response = call_api(
                    "GET",
                    "/audit",
                    params={"entity_id": review_claim_id},
                )

                if audit_response is not None:
                    st.session_state.kh_audit_events = audit_response
                    st.session_state.kh_audit_claim_id = review_claim_id

                    show_audit_table(audit_response)