import argparse
import sys
import re

from agents import writer_chain, critic_chain
from tools import web_search, scrape_url


def extract_urls(text: str):
    """Extract URLs from text."""
    return re.findall(r'https?://[^\s]+', text)


def run_research_pipeline(topic: str) -> dict:
    state = {}

    # =========================
    # STEP 1: SEARCH (NO AGENT)
    # =========================
    print("\n" + " =" * 50)
    print("step 1 - search is working ...")
    print("=" * 50)

    try:
        search_result = web_search.invoke(topic)
        state["search_results"] = search_result
    except Exception as e:
        print(f"Error in search: {e}")
        state["search_results"] = ""

    print("\n search result:\n", state["search_results"])

    # ❌ Stop if search failed
    if not state["search_results"] or "Error" in state["search_results"]:
        print("\n❌ Search failed. Stopping pipeline.")
        return state

    # =========================
    # STEP 2: SCRAPE (REAL URL)
    # =========================
    print("\n" + " =" * 50)
    print("step 2 - scraping top resource ...")
    print("=" * 50)

    urls = extract_urls(state["search_results"])

    if not urls:
        print("\n❌ No URLs found. Stopping pipeline.")
        return state

    print("\nUsing URL:", urls[0])

    try:
        scraped = scrape_url.invoke(urls[0])
        state["scraped_content"] = scraped
    except Exception as e:
        print(f"Error in scraping: {e}")
        state["scraped_content"] = ""

    print("\nScraped content:\n", state["scraped_content"][:1000])

    # ❌ Stop if scraping failed
    if not state["scraped_content"] or "Could not" in state["scraped_content"]:
        print("\n❌ Scraping failed. Stopping pipeline.")
        return state

    # =========================
    # STEP 3: WRITER
    # =========================
    print("\n" + " =" * 50)
    print("step 3 - writer is drafting report ...")
    print("=" * 50)

    research_combined = (
        f"SEARCH RESULTS:\n{state['search_results']}\n\n"
        f"SCRAPED CONTENT:\n{state['scraped_content']}"
    )

    try:
        state["report"] = writer_chain.invoke({
            "topic": topic,
            "research": research_combined
        })
    except Exception as e:
        print(f"Error in writer: {e}")
        state["report"] = "Error generating report."

    print("\nFinal Report:\n", state["report"])

    # =========================
    # STEP 4: CRITIC
    # =========================
    print("\n" + " =" * 50)
    print("step 4 - critic reviewing report ...")
    print("=" * 50)

    try:
        state["feedback"] = critic_chain.invoke({
            "report": state["report"]
        })
    except Exception as e:
        print(f"Error in critic: {e}")
        state["feedback"] = "Error generating feedback."

    print("\nCritic Report:\n", state["feedback"])

    return state


# =========================
# CLI ENTRY
# =========================
if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Run the multi-agent research pipeline."
    )

    parser.add_argument(
        "topic",
        nargs="*",
        help="Research topic"
    )

    args = parser.parse_args()

    if args.topic:
        topic = " ".join(args.topic)

    elif not sys.stdin.isatty():
        topic = sys.stdin.read().strip()

    else:
        try:
            topic = input("\nEnter a research topic: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nCancelled.")
            sys.exit(0)

    if not topic:
        parser.error("Topic is required.")

    run_research_pipeline(topic)
