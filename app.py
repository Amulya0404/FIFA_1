import os
from datetime import datetime

import streamlit as st

try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

st.set_page_config(
    page_title="StadiumGenAI - FIFA World Cup 2026",
    page_icon="🏟️",
    layout="wide",
)

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if OPENAI_AVAILABLE and OPENAI_API_KEY:
    openai.api_key = OPENAI_API_KEY

ACCESSIBILITY_MODE = st.sidebar.checkbox(
    "Enable accessibility mode",
    value=False,
    help="Increase font size, spacing, and contrast for easier reading and navigation.",
)
if ACCESSIBILITY_MODE:
    st.markdown(
        """
        <style>
        .stApp, .block-container { font-size: 18px; line-height: 1.7; }
        .stButton>button { min-height: 48px; font-size: 1rem; }
        .stTextInput>div>div>input, .stTextArea>div>div>textarea, .stSelectbox>div>div>div>div {
            font-size: 1.05rem;
        }
        .stMarkdown p, .stMarkdown li { font-size: 1.05rem; }
        .css-1y0tads { color: #0B2447; }
        .stSidebar { background-color: #f1f5f9; }
        </style>
        """,
        unsafe_allow_html=True,
    )

st.title("StadiumGenAI for FIFA World Cup 2026")
st.markdown(
    "A GenAI-powered stadium operations assistant that improves navigation, crowd management, accessibility, transport, sustainability, and staff coordination."
)

st.sidebar.header("StadiumGenAI Controls")
section = st.sidebar.radio(
    "Select a scenario",
    [
        "Stadium Pulse",
        "Fan Navigation & Multilingual Support",
        "Crowd Management & Safety",
        "Accessibility & Transport",
        "Operational Intelligence Dashboard",
        "Volunteer and Staff Support",
    ],
)

st.sidebar.markdown("---")
st.sidebar.write("Set your `OPENAI_API_KEY` in the environment to enable live GenAI responses. If no key is configured, demo mode will provide structured advisory output.")

SIMULATED_EVENT_STATES = {
    "Pre-Game Arrival": {
        "attendees": 52000,
        "entry_delay": 12,
        "transport_load": 78,
        "sustainability_score": 83,
        "queue_pressure": 73,
    },
    "Kickoff": {
        "attendees": 65000,
        "entry_delay": 5,
        "transport_load": 55,
        "sustainability_score": 88,
        "queue_pressure": 45,
    },
    "Halftime": {
        "attendees": 64500,
        "entry_delay": 8,
        "transport_load": 68,
        "sustainability_score": 85,
        "queue_pressure": 60,
    },
    "Post-Game Exit": {
        "attendees": 65000,
        "entry_delay": 18,
        "transport_load": 92,
        "sustainability_score": 79,
        "queue_pressure": 88,
    },
}


def generative_answer(system_prompt: str, user_prompt: str) -> str:
    if OPENAI_AVAILABLE and OPENAI_API_KEY:
        try:
            response = openai.ChatCompletion.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=0.7,
                max_tokens=500,
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            return f"Generative AI call failed: {e}"
    return None


@st.cache_data(show_spinner=False)
def cached_answer(system_prompt: str, user_prompt: str) -> str:
    return generative_answer(system_prompt, user_prompt)


def get_ai_response(system_prompt: str, user_prompt: str) -> str:
    response = cached_answer(system_prompt, user_prompt)
    if response is None:
        return None
    return response


def demo_response(topic: str, inputs: dict) -> str:
    if topic == "navigation":
        return (
            f"Use the nearest Gate C entrance for {inputs.get('seat', 'your seat')}. "
            f"Avoid the North Plaza if crowd density is {inputs.get('density', 'high')}. "
            f"Head towards the fan zone and concessions on the East Concourse. "
            f"Show all signage in {inputs.get('language', 'English')} and include restroom locations, accessible toilets, and family services."
        )
    if topic == "crowd":
        return (
            f"Your area is {inputs['area']} with {inputs['density']} density at {inputs['hour']}:00. "
            "Deploy two additional stewards at the busiest entry points, open the overflow lane, and update digital signage every 5 minutes. "
            "Coordinate with medical and security teams and prepare the secondary exit route if queue pressure stays above 70%."
        )
    if topic == "accessibility":
        return (
            f"For {inputs['need']} and {inputs['transport']}, offer dedicated shuttle corridors and staff escorts. "
            "Prioritize accessible drop-off points, quiet waiting areas, and audio wayfinding announcements. "
            "Share mobility-friendly maps in three languages and keep the green travel lane clear."
        )
    if topic == "operations":
        issues = inputs.get('issues', [])
        if not issues:
            return (
                "The venue is stable. Focus on guest experience, verify power and cooling systems, and keep communications open with transit partners. "
                "Monitor queue times and offer sustainability guidance through contactless menus and reusable packaging."
            )
        issue_text = ", ".join(issues)
        return (
            f"Active priority issues: {issue_text}. Recommend immediate action on the highest-risk items first. "
            "Assign a dedicated incident commander, launch a communications bulletin, and escalate staffing where crowd or transport stress exceeds 70%. "
            "Keep a sustainability lens and avoid fuel-based dispatches when electric shuttles are available."
        )
    if topic == "volunteer":
        return (
            f"Role: {inputs['role']}, Shift: {inputs['shift']}. "
            "Use the following support checklist: greet guests, verify credentials, watch for bottlenecks, and escalate safety issues immediately. "
            "Keep your radio channel open, provide reliable wayfinding, and help guests with translation or mobility needs."
        )
    return "[Demo mode] No prebuilt response available for this topic."


def assess_risk_from_density(density: str) -> str:
    if density == "Critical":
        return "High"
    if density == "High":
        return "Elevated"
    if density == "Moderate":
        return "Medium"
    return "Low"


def render_action_summary(title: str, actions: list[str]) -> None:
    with st.expander(title, expanded=True):
        for action in actions:
            st.write(f"- {action}")


def render_stadium_pulse():
    st.header("Stadium Pulse")
    state = st.selectbox("Live event stage", list(SIMULATED_EVENT_STATES.keys()))
    metrics = SIMULATED_EVENT_STATES[state]
    now = datetime.now().strftime("%H:%M:%S")

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Time", now)
    col2.metric("Attendees", f"{metrics['attendees']:,}")
    col3.metric("Transport load", f"{metrics['transport_load']}%")
    col4.metric("Queue pressure", f"{metrics['queue_pressure']}%")

    risk = "High" if metrics['queue_pressure'] >= 80 else "Medium" if metrics['queue_pressure'] >= 60 else "Low"
    st.metric("Current risk level", risk, delta=f"{metrics['queue_pressure']}% crowd pressure")

    st.markdown("### Operational health summary")
    st.info(
        f"During **{state}**, the venue has {metrics['attendees']:,} participants. "
        f"Transport load is {metrics['transport_load']}%, queue pressure is {metrics['queue_pressure']}%, and sustainability is {metrics['sustainability_score']}/100."
    )

    st.bar_chart({
        "Entry delay (min)": [metrics['entry_delay']],
        "Sustainability rating": [metrics['sustainability_score']],
        "Queue pressure": [metrics['queue_pressure']],
    })

    actions = [
        "Maintain open access lanes and update signage every 5 minutes.",
        "Deploy mobile response teams if queue pressure exceeds 75%.",
        "Keep sustainability and guest experience aligned with digital wayfinding and contactless services.",
    ]
    render_action_summary("Suggested operational actions", actions)

    if metrics['queue_pressure'] >= 80:
        st.warning("High queue pressure detected — deploy additional crowd marshals and activate alternative exits.")
    elif metrics['transport_load'] >= 85:
        st.warning("Transport load is extremely high — use shuttle optimization and redirect ride-share pick-up zones.")
    else:
        st.success("Venue status is stable. Continue real-time monitoring and share updates with the operations team.")


def render_navigation():
    st.header("Fan Navigation & Multilingual Support")
    with st.form(key="navigation_form"):
        seat = st.text_input("Seat or section", "Section 305, Row D")
        language = st.selectbox("Preferred language", ["English", "Spanish", "Arabic", "Portuguese", "French"])
        density = st.selectbox("Current local crowd density", ["Low", "Moderate", "High", "Critical"])
        response_style = st.radio("Response style", ["Concise", "Step-by-step", "Safety-first"], index=1)
        request = st.text_area(
            "Fan query",
            "Where is the fastest route to the closest restroom, merchandise, and the nearest light rail stop?",
            height=120,
        )
        submitted = st.form_submit_button("Generate navigation plan")

    if submitted:
        system = (
            "You are an AI stadium navigation assistant for FIFA World Cup 2026. Provide a step-by-step route, wayfinding tips, congestion avoidance, and inclusive guidance. "
            "Use the selected language and emphasize crowd-aware information."
        )
        prompt = (
            f"Seat: {seat}\nLanguage: {language}\nDensity: {density}\nResponse style: {response_style}\nQuery: {request}\n"
            "Deliver a short, actionable fan navigation response with recommended entrances, restrooms, and transit links."
        )
        output = get_ai_response(system, prompt)
        if output is None:
            output = demo_response("navigation", {"seat": seat, "language": language, "density": density})

        st.success(output)
        st.markdown("### Quick navigation checklist")
        st.write("- Use the nearest accessible gate based on your seat.")
        st.write("- Follow crowd-avoidance signage and stay on the recommended concourse.")
        st.write("- Choose transit options timed for lower crowd density after the match.")
        with st.expander("Accessible route preview"):
            st.write(
                f"Sample assistive message in {language}: Use the green Route A corridor for fastest entry, avoid congested plazas, and follow audio announcements at all major junctions."
            )
            st.write("Highlight tactile markers, braille wayfinding, and clear visual icons at each decision point.")


def render_crowd_management():
    st.header("Crowd Management & Safety")
    with st.form(key="crowd_form"):
        event_area = st.selectbox("Area to manage", ["North Stand", "South Plaza", "Entry Gates", "Concourse"])
        hour = st.slider("Current hour", 12, 22, 18)
        density = st.selectbox("Crowd density", ["Low", "Moderate", "High", "Critical"])
        incident = st.multiselect("Potential issue", ["Delay at gates", "Medical need", "Weather advisory", "Transit backup"])
        submitted = st.form_submit_button("Assess crowd safety")

    if submitted:
        system = (
            "You are a stadium operations intelligence system for FIFA World Cup 2026. Recommend staffing, crowd control, emergency readiness, signage changes, and adjacent area routing."
        )
        prompt = (
            f"Area: {event_area}\nHour: {hour}:00\nDensity: {density}\nIssues: {', '.join(incident) if incident else 'None'}\n"
            "Provide a concise set of actions for the operations team to improve safety and flow."
        )
        output = get_ai_response(system, prompt)
        if output is None:
            output = demo_response("crowd", {"area": event_area, "hour": hour, "density": density})

        st.success(output)
        risk = assess_risk_from_density(density)
        if risk == "High":
            st.warning("Critical crowd risk detected. Increase staffing, open all emergency passages, and brief security immediately.")
        elif risk == "Elevated":
            st.info("Elevated crowd risk. Prepare spillover routes and refresh directional signage.")
        else:
            st.success("Crowd levels are within manageable parameters.")
        with st.expander("Crowd management actions"):
            st.write("- Monitor bottlenecks with mobile cameras.")
            st.write("- Set up accessible waiting zones near primary gates.")
            st.write("- Use live alerts to move crowds away from congested plazas.")


def render_accessibility():
    st.header("Accessibility & Transport")
    with st.form(key="accessibility_form"):
        mobility_need = st.selectbox("Accessibility need", ["Wheelchair access", "Audio guidance", "Visual assistance", "Family zone"])
        transit = st.selectbox("Preferred transport support", ["Shuttle bus", "Light rail", "Taxi", "Ride-share", "Walking route"])
        accessibility_message = st.text_area(
            "Additional access challenge",
            "Support guests with reduced mobility and guide them to the nearest accessible entry.",
            height=120,
        )
        submitted = st.form_submit_button("Build accessibility plan")

    if submitted:
        system = (
            "You are an accessibility planner for a major sports venue. Create inclusive transport planning, accessible route guides, and volunteer support recommendations for World Cup guests."
        )
        prompt = (
            f"Need: {mobility_need}\nTransport: {transit}\nChallenge: {accessibility_message}\n"
            "Generate a clear, inclusive action plan with sustainability and real-time convenience in mind."
        )
        output = get_ai_response(system, prompt)
        if output is None:
            output = demo_response("accessibility", {"need": mobility_need, "transport": transit})

        st.success(output)
        st.markdown("### Accessibility action checklist")
        st.write("- Reserve dedicated accessible drop-off points and volunteer escorts.")
        st.write("- Publish audio, visual, and language support details at key entrances.")
        st.write("- Ensure green travel lanes are safe and well-signed.")
        with st.expander("Assistive support preview"):
            st.write(
                "Provide short, clear voice prompts, high-contrast signage, and simplified route labels so guests with visual or hearing needs can move confidently."
            )


def render_dashboard():
    st.header("Operational Intelligence Dashboard")
    st.write("Monitor venue performance, prioritize issues, and generate a concise incident action plan.")
    with st.form(key="dashboard_form"):
        active_issues = st.multiselect(
            "Active operational issues",
            ["Queue delays", "Parking overflow", "Power load", "Weather delay", "Medical support", "Vendor service", "Sustainability alerts"],
        )
        sustainability_goal = st.selectbox("Priority objective", ["Guest experience", "Safety", "Sustainability", "Transport efficiency", "Staff coordination"])
        submitted = st.form_submit_button("Generate dashboard summary")

    if submitted:
        system = (
            "You are a venue operations intelligence specialist. Provide a concise dashboard summary, risk escalation steps, and a clear prioritized action plan for stadium managers."
        )
        prompt = (
            f"Active issues: {', '.join(active_issues) if active_issues else 'None'}\nPriority: {sustainability_goal}\n"
            "Return a prioritized set of actions, responsible roles, and quick-win recommendations."
        )
        output = get_ai_response(system, prompt)
        if output is None:
            output = demo_response("operations", {"issues": active_issues})

        st.success(output)
        st.markdown("### Coordinated response checklist")
        st.write("- Assign a lead for the highest priority issue.")
        st.write("- Notify transport, security, and medical teams with a unified update.")
        st.write("- Use digital signage and mobile alerts to reduce congestion.")
        st.info("Use clear, accessible alerts for guests and staff when safety or accessibility issues arise.")


def render_volunteer_support():
    st.header("Volunteer and Staff Support")
    with st.form(key="volunteer_form"):
        role = st.selectbox("Role", ["Entry gate staff", "Guest services", "Medical team", "Security patrol", "Hospitality assistant"])
        shift = st.selectbox("Shift", ["Morning", "Afternoon", "Evening"])
        scenario = st.text_area(
            "Support scenario",
            "Help a guest with mobility needs get to the accessible viewing area.",
            height=120,
        )
        submitted = st.form_submit_button("Generate staff guidance")

    if submitted:
        system = (
            "You are a volunteer support coach for a major sports tournament. Provide empathetic, efficient, and safety-first guidance for staff and volunteers."
        )
        prompt = (
            f"Role: {role}\nShift: {shift}\nScenario: {scenario}\n"
            "Give a checklist and recommended actions for this staff member."
        )
        output = get_ai_response(system, prompt)
        if output is None:
            output = demo_response("volunteer", {"role": role, "shift": shift})
        st.success(output)
        st.markdown("### Volunteer support checklist")
        st.write("- Greet fans warmly and confirm their needs clearly.")
        st.write("- Keep your radio open and escalate any crowd safety issues immediately.")
        st.write("- Assist with translations, mobility, and route directions for guests.")
        st.info("Use simple language and visible directional cues when working with guests who have accessibility needs.")
    st.markdown("---")
    st.markdown(
        "### Notes\n"
        "- Live generative responses are available if `OPENAI_API_KEY` is set.\n"
        "- The app includes a realistic operations pulse, advisory scenarios, and multi-role support.\n"
        "- For production, deploy to Streamlit Cloud, Azure App Service, or another managed host.\n"
    )
    if OPENAI_AVAILABLE and OPENAI_API_KEY:
        st.success("Live OpenAI GenAI enabled: responses are generated in real time.")
    else:
        st.warning("Demo mode active: no OpenAI key found. Set OPENAI_API_KEY to use live GenAI responses.")
    st.markdown("**Local UI/UX:** http://localhost:8501")


def main():
    if section == "Stadium Pulse":
        render_stadium_pulse()
    elif section == "Fan Navigation & Multilingual Support":
        render_navigation()
    elif section == "Crowd Management & Safety":
        render_crowd_management()
    elif section == "Accessibility & Transport":
        render_accessibility()
    elif section == "Operational Intelligence Dashboard":
        render_dashboard()
    else:
        render_volunteer_support()
    render_footer()


if __name__ == "__main__":
    main()
