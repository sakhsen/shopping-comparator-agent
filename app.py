from dotenv import load_dotenv
load_dotenv()

import os
import pandas as pd
import streamlit as st
from langchain.agents import create_agent
from langchain_anthropic import ChatAnthropic
from langchain_tavily import TavilySearch
from pydantic import BaseModel

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="India Shopping Comparator",
    page_icon="🛒",
    layout="wide",
)

# ── Structured output models ──────────────────────────────────────────────────
class PortalResult(BaseModel):
    portal: str
    price: str
    key_features: list[str]
    rating: str
    delivery: str
    url: str


class ComparisonTable(BaseModel):
    portals: list[PortalResult]


# ── Agent setup (cached so it only runs once per session) ────────────────────
@st.cache_resource
def build_agent():
    llm = ChatAnthropic(
        model="claude-sonnet-4-6",
        api_key=os.getenv("ANTHROPIC_API_KEY"),
        temperature=0.7,
    )

    search_tool = TavilySearch(
        api_key=os.getenv("TAVILY_API_KEY"),
        max_results=3,
        search_depth="advanced",
        include_domains=["amazon.in", "flipkart.com", "meesho.com"],
        include_answers=True,
    )

    SYSTEM_PROMPT = (
        "You are a smart shopping assistant helping Indian consumers compare products.\n\n"
        "Your job:\n"
        "1. Search Amazon.in, Flipkart, and Meesho separately for the product\n"
        "2. Find the price, key features, rating, and delivery info from each\n"
        "3. For each portal, include the DIRECT product page URL (e.g. amazon.in/dp/XXXXX or "
        "flipkart.com/product/p/itm...) — never the portal homepage\n"
        "4. Compare all three portals\n"
        "5. Recommend the BEST portal to buy from with a clear reason\n\n"
        'Always search with "site:amazon.in", "site:flipkart.com", "site:meesho.com" '
        "to target each portal specifically."
    )

    agent = create_agent(model=llm, tools=[search_tool], system_prompt=SYSTEM_PROMPT)
    extraction_llm = llm.with_structured_output(ComparisonTable)
    return agent, extraction_llm


# ── Extraction helper ─────────────────────────────────────────────────────────
def extract_table_data(extraction_llm, raw_response: str, product_name: str) -> list[dict]:
    prompt = (
        f"Extract the shopping comparison data for each portal from the text below.\n"
        f"Product: {product_name}\n\nShopping comparison text:\n{raw_response}"
    )
    result: ComparisonTable = extraction_llm.invoke(prompt)
    return [p.model_dump() for p in result.portals]


# ── UI ────────────────────────────────────────────────────────────────────────
st.title("🛒 India Shopping Comparator")
st.caption("Powered by LangChain + Claude · Searches Amazon.in, Flipkart & Meesho in real time")

product = st.text_input(
    "Product name",
    placeholder="e.g. Sony WH-1000XM5 headphones",
    label_visibility="collapsed",
)

search_clicked = st.button("Compare prices", type="primary", disabled=not product)

if search_clicked and product:
    agent, extraction_llm = build_agent()

    with st.spinner(f"Searching for **{product}** across Amazon, Flipkart & Meesho…"):
        try:
            result = agent.invoke({
                "messages": [(
                    "human",
                    f"Compare prices and features for '{product}' on Amazon.in, Flipkart, and Meesho. "
                    f"Search each site separately. Find price, features, rating, delivery. "
                    f"Then recommend which portal is best to buy from and why."
                )]
            })
            raw_response = result["messages"][-1].content
            comparison = extract_table_data(extraction_llm, raw_response, product)
        except Exception as e:
            st.error(f"Search failed: {e}")
            st.stop()

    # ── Comparison table ──────────────────────────────────────────────────────
    st.subheader("Price & feature comparison")

    rows = []
    for item in comparison:
        features = item.get("key_features", [])
        rows.append({
            "Portal": item.get("portal", ""),
            "Price (INR)": item.get("price", ""),
            "Key Features": " · ".join(features[:4]) + (f" (+{len(features)-4} more)" if len(features) > 4 else ""),
            "Rating": item.get("rating", ""),
            "Delivery": item.get("delivery", ""),
            "URL": item.get("url", ""),
        })

    df = pd.DataFrame(rows)

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "URL": st.column_config.LinkColumn("URL", display_text="View"),
        },
    )

    # ── Recommendation ────────────────────────────────────────────────────────
    st.subheader("🏆 Recommendation")
    st.info(raw_response)