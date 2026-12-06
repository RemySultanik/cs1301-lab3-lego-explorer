# Lab 3: API data page
# TODO: Rename this file to fit your page. Keep the number at the front, since it sets the
#       page's order in the sidebar (for example, 2_Pokedex.py).
#
# This page shows data from your API, processed with your own Python code. No AI on this page.
# It should have:
#   - at least 2 meaningful user inputs (for example st.selectbox, st.text_input, st.slider)
#   - at least 2 dynamic visuals that change based on the user's input: charts, displays of
#     images, or other visualizations (see the example website for examples!)

import requests
import streamlit as st


# --------------------------------------------------
# DOWNLOAD LEGO DATA
# --------------------------------------------------

@st.cache_data(ttl=86400)
def get_lego_data(api_key):
    """Download LEGO sets from Rebrickable and cache the results."""

    url = "https://rebrickable.com/api/v3/lego/sets/"
    headers = {"Authorization": f"key {api_key}"}
    params = {"page_size": 1000}

    legoData = []

    with requests.Session() as session:
        while url:
            response = session.get(
                url,
                headers=headers,
                params=params,
                timeout=30
            )

            response.raise_for_status()
            pageData = response.json()

            legoData.extend(pageData["results"])

            url = pageData["next"]
            params = None

    return legoData


# Load the data
st.title("LEGO Set Data Explorer")

try:
    with st.spinner("Loading LEGO set data..."):
        key = st.secrets["REBRICKABLE_API_KEY"]
        legoData = get_lego_data(key)

except Exception as error:
    st.error(f"Could not load LEGO data: {error}")
    st.stop()


# --------------------------------------------------
# ORGANIZE DATA BY YEAR
# --------------------------------------------------

yearParts = {}
yearCount = {}
setsInYear = {}

for item in legoData:
    year = item["year"]
    parts = item["num_parts"]

    if year not in yearParts:
        yearParts[year] = 0
        yearCount[year] = 0
        setsInYear[year] = []

    setsInYear[year].append(item)
    yearParts[year] += parts
    yearCount[year] += 1


availableYears = sorted(yearParts.keys())


# --------------------------------------------------
# CHART 1: AVERAGE PIECES PER YEAR
# --------------------------------------------------

st.header("Average Number of Pieces in LEGO Sets per Year")

col1, col2 = st.columns(2)

with col1:
    minSelection = st.selectbox(
        "Select a minimum year",
        availableYears,
        index=0
    )

with col2:
    validMaxYears = [
        year for year in availableYears
        if year >= minSelection
    ]

    maxSelection = st.selectbox(
        "Select a maximum year",
        validMaxYears,
        index=len(validMaxYears) - 1
    )


avgDict = {
    "Year": [],
    "Average Parts": []
}

for year in availableYears:
    if minSelection <= year <= maxSelection:
        average = yearParts[year] / yearCount[year]

        avgDict["Year"].append(str(year))
        avgDict["Average Parts"].append(average)


st.line_chart(
    data=avgDict,
    x="Year",
    y="Average Parts",
    color="#FF0000"
)


# --------------------------------------------------
# CHART 2: TOP 10 LARGEST SETS BY YEAR
# --------------------------------------------------

st.header("Top 10 LEGO Sets by Number of Pieces")

yearSelection = st.selectbox(
    "Select a year",
    availableYears,
    index=len(availableYears) - 1,
    key="yearSelection"
)

yearSets = setsInYear[yearSelection]

# Sort sets from largest to smallest
top10Sorted = sorted(
    yearSets,
    key=lambda item: item["num_parts"],
    reverse=True
)[:10]


top10Dict = {
    "Name": [],
    "Parts": []
}

for item in top10Sorted:
    top10Dict["Name"].append(item["name"])
    top10Dict["Parts"].append(item["num_parts"])


st.bar_chart(
    data=top10Dict,
    x="Name",
    y="Parts",
    sort=False
)
