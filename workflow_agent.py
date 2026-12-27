
# ============================================================
# ZIPPTO NIGHT OWL - DYNAMIC BUSINESS WORKFLOW AGENT
# ============================================================

import json
import operator
from pathlib import Path
from typing import TypedDict, Annotated

import pandas as pd

from langchain_ollama import ChatOllama
from langgraph.graph import StateGraph, START, END


# STEP 1: DEFINE AGENT STATE

class AgentState(TypedDict, total=False):
    user_request: str
    categories: list[str]
    workflow_plans: Annotated[list[str], operator.add]


# STEP 2: CONNECT LOCAL AI MODEL

llm = ChatOllama(
    model="llama3.2:latest",
    temperature=0,
    format="json"
)


# STEP 3: CLASSIFY USER REQUEST

def classify_request(state: AgentState):

    prompt = f"""
    You are an intelligent business workflow router
    for Zippto Night Owl.

    Select the correct workflows for the user's question.

    AVAILABLE WORKFLOWS:

    - data_analysis
    - profitability
    - forecasting
    - recommendations
    - general

    CLASSIFICATION RULES:

    1. DATA_ANALYSIS:
       Select for questions about:
       GMV, net GMV, revenue, orders, AOV,
       city rankings, order share, repeat rate,
       refund rate, delivery performance and KPIs.

    2. PROFITABILITY:
       Select for questions about:
       contribution margin, losses, costs,
       profit and unprofitable cities.

    3. FORECASTING:
       Select for questions about:
       future demand, future orders,
       predictions and trends.

    4. RECOMMENDATIONS:
       Select when the user asks for:
       suggestions, solutions, improvements
       or business actions.

    5. GENERAL:
       Select only for questions unrelated
       to the above workflows.

    IMPORTANT EXAMPLES:

    Question: Which city generates the highest net GMV?
    Answer: ["data_analysis"]

    Question: Why is Hyderabad losing money?
    Answer: ["profitability"]

    Question: Suggest ways to improve Hyderabad profitability.
    Answer: ["profitability", "recommendations"]

    Question: Forecast next week's night orders.
    Answer: ["forecasting"]

    Question: Analyse Hyderabad's losses and suggest improvements.
    Answer: ["profitability", "recommendations"]

    Question: What is the order count and refund rate?
    Answer: ["data_analysis"]

    Do not select recommendations unless explicitly requested.

    Return valid JSON only:
    {{"categories": ["data_analysis"]}}

    USER QUESTION:
    {state['user_request']}
    """

    response = llm.invoke(prompt)

    result = json.loads(response.content)

    allowed = [
        "data_analysis",
        "profitability",
        "forecasting",
        "recommendations",
        "general"
    ]

    categories = result.get("categories", ["general"])

    if not isinstance(categories, list):
        categories = ["general"]

    categories = [
        item for item in categories
        if item in allowed
    ]

    categories = list(dict.fromkeys(categories))

    if not categories:
        categories = ["general"]

    # General is used only when no specialist workflow is selected
    if len(categories) > 1 and "general" in categories:
        categories.remove("general")

    print("\nAgent selected workflows:", categories)

    return {"categories": categories}


# STEP 4: DATA ANALYSIS WORKFLOW

def data_analysis(state: AgentState):

    folder = Path(__file__).resolve().parent / "analysis_results"

    q2 = pd.read_csv(folder / "Q2_result.csv")

    # Sort cities by net GMV
    q2 = q2.sort_values(
        by="net_gmv",
        ascending=False
    ) if "net_gmv" in q2.columns else q2

    # Identify the highest GMV city
    highest_city = q2.iloc[0]

    report = f"""
    ========================================
    ZIPPTO BUSINESS DATA ANALYSIS
    ========================================

    CITY-WISE NET GMV:

    {q2.to_string(index=False)}

    HIGHEST NET GMV CITY:
    {highest_city.iloc[0]}

    HIGHEST CITY VALUE:
    {highest_city.iloc[1]}

    BUSINESS INSIGHT:

    {highest_city.iloc[0]} generates the highest
    net GMV among the four cities.
    """

    return {"workflow_plans": [report]}


# STEP 5: PROFITABILITY WORKFLOW

def profitability(state: AgentState):

    folder = Path(__file__).resolve().parent / "analysis_results"

    q6 = pd.read_csv(folder / "Q6_result.csv")
    q7 = pd.read_csv(folder / "Q7_result.csv")

    day = q6[q6["period"] == "Day"].iloc[0]
    night = q6[q6["period"] == "Night"].iloc[0]

    worst_city = q7.loc[
        q7["contribution_margin_per_night_order"].idxmin()
    ]

    report = f"""
    ========================================
    ZIPPTO PROFITABILITY ANALYSIS
    ========================================

    DAY CONTRIBUTION PER ORDER:
    Rs. {day['contribution_margin_per_order']:.2f}

    NIGHT CONTRIBUTION PER ORDER:
    Rs. {night['contribution_margin_per_order']:.2f}

    DAY ORDERS:
    {int(day['order_count'])}

    NIGHT ORDERS:
    {int(night['order_count'])}

    NIGHT ALLOCATED STORE COST:
    Rs. {night['allocated_store_cost']:,.2f}

    CITY-WISE NIGHT PROFITABILITY:

    {q7.to_string(index=False)}

    WORST-PERFORMING CITY:
    {worst_city['city']}

    CITY CONTRIBUTION PER NIGHT ORDER:
    Rs. {worst_city['contribution_margin_per_night_order']:.2f}

    KEY FINDING:

    Night operations lose Rs.
    {abs(night['contribution_margin_per_order']):.2f}
    per order after allocated store costs.
    """

    return {"workflow_plans": [report]}


# STEP 6: FORECASTING WORKFLOW

def forecasting(state: AgentState):

    return {
        "workflow_plans": [
            """
            FORECASTING WORKFLOW

            The forecasting workflow has been selected.

            Historical demand analysis and statistical
            forecasting execution will be implemented
            in the next development stage.
            """
        ]
    }


# STEP 7: RECOMMENDATIONS WORKFLOW

def recommendations(state: AgentState):

    folder = Path(__file__).resolve().parent / "analysis_results"

    q7 = pd.read_csv(folder / "Q7_result.csv")

    worst_city = q7.loc[
        q7["contribution_margin_per_night_order"].idxmin()
    ]

    report = f"""
    ========================================
    ZIPPTO BUSINESS RECOMMENDATIONS
    ========================================

    WORST-PERFORMING CITY:
    {worst_city['city']}

    CONTRIBUTION PER NIGHT ORDER:
    Rs. {worst_city['contribution_margin_per_night_order']:.2f}

    RECOMMENDED ACTIONS:

    1. Investigate rider costs and delivery
       efficiency in the weakest city.

    2. Improve night order density before
       expanding midnight operations.

    3. Review night store operating costs.

    4. Test targeted promotions to increase
       profitable night order volume.

    5. Monitor contribution margin before
       expanding to additional stores.

    These recommendations are based on
    the available profitability results.
    """

    return {"workflow_plans": [report]}


# STEP 8: GENERAL WORKFLOW

def general(state: AgentState):

    return {
        "workflow_plans": [
            "GENERAL: Please ask a Zippto business-related question."
        ]
    }


# STEP 9: BUILD LANGGRAPH

builder = StateGraph(AgentState)

builder.add_node("classify_request", classify_request)
builder.add_node("data_analysis", data_analysis)
builder.add_node("profitability", profitability)
builder.add_node("forecasting", forecasting)
builder.add_node("recommendations", recommendations)
builder.add_node("general", general)


# STEP 10: ROUTE WORKFLOWS

def route_workflow(state: AgentState):
    return state["categories"]


builder.add_edge(START, "classify_request")

builder.add_conditional_edges(
    "classify_request",
    route_workflow,
    {
        "data_analysis": "data_analysis",
        "profitability": "profitability",
        "forecasting": "forecasting",
        "recommendations": "recommendations",
        "general": "general"
    }
)


# STEP 11: COMBINE RESULTS

def combine_results(state: AgentState):
    return {}


builder.add_node("combine_results", combine_results)

for node in [
    "data_analysis",
    "profitability",
    "forecasting",
    "recommendations",
    "general"
]:
    builder.add_edge(node, "combine_results")

builder.add_edge("combine_results", END)


# STEP 12: COMPILE AGENT

agent = builder.compile()


# STEP 13: RUN AGENT

if __name__ == "__main__":

    print("\n====================================")
    print(" ZIPPTO DYNAMIC WORKFLOW AGENT")
    print("====================================")

    while True:

        user_request = input(
            "\nAsk your business question (type exit to stop): "
        )

        if user_request.lower().strip() == "exit":
            print("Agent stopped.")
            break

        try:

            result = agent.invoke({
                "user_request": user_request,
                "workflow_plans": []
            })

            print("\nSELECTED WORKFLOWS")
            print("------------------")

            for plan in result.get("workflow_plans", []):
                print("\n" + plan)

        except Exception as error:

            print("\nAgent error:", error)
 