# Lab 4: LEGO Agent with Tools
# AI assistance was used to help write and organize the tool functions.

import requests
import streamlit as st
from pydantic_ai import Agent


# --------------------------------------------------
# TOOL 1: Find the largest LEGO sets
# Data-processing function
# --------------------------------------------------

def largest_sets(year: int = None, limit: int = 5) -> dict:
    """Find the largest LEGO sets, optionally from a specific year.

    Args:
        year: Optional release year, e.g. 2021.
        limit: Number of largest sets to return. Defaults to 5.
    """
    try:
        api_key = st.secrets["REBRICKABLE_API_KEY"]

        params = {
            "page_size": 1000,
            "ordering": "-num_parts"
        }

        if year is not None:
            params["year"] = year

        response = requests.get(
            "https://rebrickable.com/api/v3/lego/sets/",
            headers={"Authorization": f"key {api_key}"},
            params=params,
            timeout=20
        )

        response.raise_for_status()
        sets = response.json()["results"]

        # Filter by year locally too, so only matching sets are returned.
        if year is not None:
            sets = [
                lego_set for lego_set in sets
                if lego_set["year"] == year
            ]

        # Sort by piece count and keep only the requested number.
        sets.sort(key=lambda lego_set: lego_set["num_parts"], reverse=True)
        sets = sets[:max(1, limit)]

        largest = []

        for lego_set in sets:
            largest.append({
                "name": lego_set["name"],
                "set_number": lego_set["set_num"],
                "year": lego_set["year"],
                "pieces": lego_set["num_parts"]
            })

        return {
            "year": year if year is not None else "All years",
            "number_of_sets_returned": len(largest),
            "sets": largest
        }

    except requests.exceptions.HTTPError as error:
        if error.response is not None and error.response.status_code == 429:
            return {"error": "Rebrickable rate limit reached. Please wait and try again."}
        return {"error": f"Could not retrieve LEGO sets: {error}"}

    except Exception as error:
        return {"error": str(error)}


# --------------------------------------------------
# TOOL 2: Compare LEGO themes
# Data-processing function
# --------------------------------------------------

def compare_themes(theme1: str, theme2: str) -> dict:
    """Compare two LEGO themes by number of sets and average pieces.

    Args:
        theme1: First LEGO theme, e.g. "Technic".
        theme2: Second LEGO theme, e.g. "Star Wars".
    """
    try:
        api_key = st.secrets["REBRICKABLE_API_KEY"]
        headers = {"Authorization": f"key {api_key}"}

        response = requests.get(
            "https://rebrickable.com/api/v3/lego/themes/",
            headers=headers,
            params={"page_size": 1000},
            timeout=20
        )

        response.raise_for_status()
        themes = response.json()["results"]

        comparison = []

        for name in [theme1, theme2]:

            theme = None

            for item in themes:
                if item["name"].lower() == name.lower():
                    theme = item
                    break

            if theme is None:
                comparison.append({
                    "theme": name,
                    "error": "Theme not found"
                })
                continue

            response = requests.get(
                "https://rebrickable.com/api/v3/lego/sets/",
                headers=headers,
                params={
                    "theme_id": theme["id"],
                    "page_size": 1000
                },
                timeout=20
            )

            response.raise_for_status()
            sets = response.json()["results"]

            total_pieces = 0

            for lego_set in sets:
                total_pieces += lego_set["num_parts"]

            average = total_pieces / len(sets) if sets else 0

            comparison.append({
                "theme": theme["name"],
                "number_of_sets": len(sets),
                "average_pieces": round(average, 2)
            })

        return {"comparison": comparison}

    except requests.exceptions.HTTPError as error:
        if error.response is not None and error.response.status_code == 429:
            return {"error": "Rebrickable rate limit reached. Please wait and try again."}
        return {"error": f"Could not compare LEGO themes: {error}"}

    except Exception as error:
        return {"error": str(error)}


# --------------------------------------------------
# TOOL 3: Explore a LEGO theme
# Extra tool based on project plan
# --------------------------------------------------

def theme_sets(theme_name: str) -> dict:
    """Find LEGO sets belonging to a particular theme.

    Args:
        theme_name: LEGO theme to explore, e.g. "Technic".
    """
    try:
        api_key = st.secrets["REBRICKABLE_API_KEY"]
        headers = {"Authorization": f"key {api_key}"}

        response = requests.get(
            "https://rebrickable.com/api/v3/lego/themes/",
            headers=headers,
            params={"page_size": 1000},
            timeout=20
        )

        response.raise_for_status()
        themes = response.json()["results"]

        theme = None

        for item in themes:
            if item["name"].lower() == theme_name.lower():
                theme = item
                break

        if theme is None:
            return {"error": f"No theme named {theme_name} was found."}

        response = requests.get(
            "https://rebrickable.com/api/v3/lego/sets/",
            headers=headers,
            params={
                "theme_id": theme["id"],
                "page_size": 100
            },
            timeout=20
        )

        response.raise_for_status()
        sets = response.json()["results"]

        set_list = []

        for lego_set in sets:
            set_list.append({
                "name": lego_set["name"],
                "set_number": lego_set["set_num"],
                "year": lego_set["year"],
                "pieces": lego_set["num_parts"]
            })

        return {
            "theme": theme["name"],
            "sets": set_list,
            "number_of_sets_returned": len(set_list)
        }

    except requests.exceptions.HTTPError as error:
        if error.response is not None and error.response.status_code == 429:
            return {"error": "Rebrickable rate limit reached. Please wait and try again."}
        return {"error": f"Could not retrieve theme sets: {error}"}

    except Exception as error:
        return {"error": str(error)}


# --------------------------------------------------
# TOOL 4: Analyze LEGO theme release trends
# Extra tool based on project plan
# --------------------------------------------------

def theme_trends(theme_name: str) -> dict:
    """Count how many LEGO sets a theme released each year.

    Args:
        theme_name: LEGO theme to analyze, e.g. "Technic".
    """
    try:
        api_key = st.secrets["REBRICKABLE_API_KEY"]
        headers = {"Authorization": f"key {api_key}"}

        response = requests.get(
            "https://rebrickable.com/api/v3/lego/themes/",
            headers=headers,
            params={"page_size": 1000},
            timeout=20
        )

        response.raise_for_status()
        themes = response.json()["results"]

        theme = None

        for item in themes:
            if item["name"].lower() == theme_name.lower():
                theme = item
                break

        if theme is None:
            return {"error": f"No theme named {theme_name} was found."}

        response = requests.get(
            "https://rebrickable.com/api/v3/lego/sets/",
            headers=headers,
            params={
                "theme_id": theme["id"],
                "page_size": 1000
            },
            timeout=20
        )

        response.raise_for_status()
        sets = response.json()["results"]

        trends = {}

        for lego_set in sets:
            year = str(lego_set["year"])

            if year not in trends:
                trends[year] = 0

            trends[year] += 1

        return {
            "theme": theme["name"],
            "yearly_releases": trends
        }

    except requests.exceptions.HTTPError as error:
        if error.response is not None and error.response.status_code == 429:
            return {"error": "Rebrickable rate limit reached. Please wait and try again."}
        return {"error": f"Could not retrieve release trends: {error}"}

    except Exception as error:
        return {"error": str(error)}


# --------------------------------------------------
# AGENT
# --------------------------------------------------

agent = Agent(
    "google:gemini-3.5-flash-lite",
    instructions=(
        "You are a helpful LEGO expert. "
        "Only answer questions about LEGO sets and themes. "
        "Use your tools to retrieve real LEGO data instead of guessing. "
        "Use largest_sets for questions about the largest LEGO sets. "
        "When the user asks for a specific year, pass that year to the year argument. "
        "When the user asks for a number of sets, pass that number to the limit argument. "
        "If the user does not give a year, search across all years. "
        "If the user does not give a number, return the default five sets. "
        "Use compare_themes to compare two themes. "
        "Use theme_sets to find sets in a particular theme. "
        "Use theme_trends to analyze yearly theme releases. "
        "Explain results clearly and do not invent information."
    ),
    tools=[
        largest_sets,
        compare_themes,
        theme_sets,
        theme_trends
    ]
)


# --------------------------------------------------
# STREAMLIT PAGE
# --------------------------------------------------

st.title("🧱 LEGO Agent")

st.write(
    "Explore LEGO sets and themes using real LEGO data. "
    "Ask questions in your own words!"
)

st.markdown("""
- 📚 **Largest sets:** "What is the largest LEGO set ever?"
- ⚖️ **Theme comparison:** "Compare Star Wars and Technic."
- 🧩 **Theme explorer:** "Show me Technic LEGO sets."
- 📈 **Release trends:** "How many Technic sets came out each year?"
""")

st.caption(
    "Use the tabs below to chat with the agent, "
    "view results, and see which tools it used."
)


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "lego_agent_messages" not in st.session_state:
    st.session_state.lego_agent_messages = [
        {
            "role": "assistant",
            "content": (
                "Hi! I'm your LEGO Agent. Ask me about LEGO sets, "
                "themes, or release trends!"
            )
        }
    ]

if "lego_agent_history" not in st.session_state:
    st.session_state.lego_agent_history = []

if "lego_agent_runs" not in st.session_state:
    st.session_state.lego_agent_runs = []


# Clear chat
if st.button("Clear chat"):
    st.session_state.lego_agent_messages = [
        {
            "role": "assistant",
            "content": (
                "Hi! I'm your LEGO Agent. Ask me about LEGO sets, "
                "themes, or release trends!"
            )
        }
    ]

    st.session_state.lego_agent_history = []
    st.session_state.lego_agent_runs = []
    st.rerun()


# --------------------------------------------------
# TABS
# --------------------------------------------------

chat_tab, results_tab, steps_tab = st.tabs(
    ["💬 Chat", "📊 Results", "🔧 Tool Steps"]
)


# --------------------------------------------------
# CHAT TAB
# --------------------------------------------------

with chat_tab:

    st.header("Chat with the LEGO Agent")

    for msg in st.session_state.lego_agent_messages:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])


# --------------------------------------------------
# RESULTS TAB
# --------------------------------------------------

with results_tab:

    st.header("LEGO Data Results")

    if st.session_state.lego_agent_runs:

        selected = st.selectbox(
            "Select a question:",
            range(len(st.session_state.lego_agent_runs)),
            index=len(st.session_state.lego_agent_runs) - 1,
            format_func=lambda i: (
                f"{i + 1}. "
                f"{st.session_state.lego_agent_runs[i]['question']}"
            )
        )

        current_run = st.session_state.lego_agent_runs[selected]

        st.write("**Question:**")
        st.write(current_run["question"])

        for step in current_run["steps"]:

            if step["type"] == "result":

                data = step["details"]

                st.divider()
                st.subheader(step["tool"])

                if isinstance(data, dict):

                    if "error" in data:
                        st.error(data["error"])

                    elif "sets" in data:
                        if "year" in data:
                            st.write(f"**Release year:** {data['year']}")

                        if "number_of_sets_returned" in data:
                            st.write(
                                f"**Sets shown:** {data['number_of_sets_returned']}"
                            )

                        set_table = data["sets"].copy()

                        if step["tool"] == "largest_sets":
                            for number, lego_set in enumerate(set_table, start=1):
                                lego_set["rank"] = number

                            set_table = [
                                {
                                    "Rank": lego_set["rank"],
                                    "Set name": lego_set["name"],
                                    "Set number": lego_set["set_number"],
                                    "Year": lego_set["year"],
                                    "Pieces": lego_set["pieces"]
                                }
                                for lego_set in set_table
                            ]

                        st.dataframe(
                            set_table,
                            use_container_width=True,
                            hide_index=True
                        )

                    elif "comparison" in data:
                        st.dataframe(
                            data["comparison"],
                            use_container_width=True
                        )

                        averages = {}

                        for item in data["comparison"]:
                            if "average_pieces" in item:
                                averages[item["theme"]] = item["average_pieces"]

                        if averages:
                            st.bar_chart(averages)

                    elif "yearly_releases" in data:
                        st.write(f"Theme: {data['theme']}")
                        st.bar_chart(data["yearly_releases"])
                        st.json(data["yearly_releases"])

                    else:
                        st.json(data)

                else:
                    st.write(data)

    else:
        st.info("Ask the LEGO Agent a question to see results here.")


# --------------------------------------------------
# TOOL STEPS TAB
# --------------------------------------------------

with steps_tab:

    st.header("Agent Tool Activity")

    if st.session_state.lego_agent_runs:

        selected = st.selectbox(
            "Select a question:",
            range(len(st.session_state.lego_agent_runs)),
            index=len(st.session_state.lego_agent_runs) - 1,
            format_func=lambda i: (
                f"{i + 1}. "
                f"{st.session_state.lego_agent_runs[i]['question']}"
            ),
            key="steps_question_select"
        )

        current_run = st.session_state.lego_agent_runs[selected]

        st.write("**Question:**")
        st.write(current_run["question"])

        if not current_run["steps"]:
            st.info("No tools were called.")

        for number, step in enumerate(current_run["steps"], start=1):

            with st.expander(
                f"Step {number}: {step['tool']} ({step['type']})"
            ):
                st.json(step["details"])

    else:
        st.info("Tool calls will appear here after you ask a question.")


# --------------------------------------------------
# CHAT INPUT AND AGENT
# --------------------------------------------------

prompt = st.chat_input("Ask the LEGO Agent...")

if prompt:

    st.session_state.lego_agent_messages.append({
        "role": "user",
        "content": prompt
    })

    try:
        with st.spinner("Looking through LEGO data..."):

            result = agent.run_sync(
                prompt,
                message_history=st.session_state.lego_agent_history[-10:]
            )

        reply = result.output
        st.session_state.lego_agent_history = result.all_messages()

        # Collect tool calls and results
        steps = []

        for message in result.new_messages():
            for part in message.parts:

                if part.part_kind == "tool-call":
                    steps.append({
                        "type": "call",
                        "tool": part.tool_name,
                        "details": part.args_as_dict()
                    })

                elif part.part_kind == "tool-return":
                    steps.append({
                        "type": "result",
                        "tool": part.tool_name,
                        "details": part.content
                    })

    except Exception as error:
        reply = "Sorry, something went wrong. Please try again."
        steps = []
        st.error(error)

    st.session_state.lego_agent_messages.append({
        "role": "assistant",
        "content": reply
    })

    st.session_state.lego_agent_runs.append({
        "question": prompt,
        "answer": reply,
        "steps": steps
    })

    st.rerun()
