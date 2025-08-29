import streamlit as st
import tldextract
from duckduckgo_search import DDGS
import time

def normalize_domain(url):
    """Extract registered domain (handles www., subdomains, country TLDs)."""
    try:
        return tldextract.extract(url).registered_domain
    except:
        return None

st.title('Fake News Detector')
st.write('Enter a news article below to check its credibility by verifying the URLs against trusted sources.')

article_text = st.text_area("Paste your news article here:")

if article_text:
    trusted_domains_set = st.text_area("Enter trusted domains (comma-separated):", "nytimes.com, bbc.com, reuters.com")
    trusted_cleaned = {normalize_domain(u.strip()) for u in trusted_domains_set.split(',') if normalize_domain(u.strip())}

    search_text = ". ".join(article_text.split(". ")[:2])  # first 2 sentences
    queries = [
        f'"{search_text}"',   # exact match
        search_text           # relaxed match
    ]

    found_on_trusted_site = False
    search_results_list = []

    st.write("Searching trusted sources...")

    with DDGS() as ddgs:
        for q in queries:
            for domain in trusted_cleaned:
                search_query = f'{q} site:{domain}'
                try:
                    time.sleep(1)
                    results = ddgs.text(search_query, max_results=10)

                    for r in results:
                        result_link = r.get('url') or r.get('href') or r.get('link')
                        result_title = r.get('title', 'No title available')

                        if result_link:
                            result_domain = normalize_domain(result_link)
                            if result_domain in trusted_cleaned:
                                found_on_trusted_site = True
                                search_results_list.append(f"- [{result_title}]({result_link})")

                except Exception as e:
                    st.error(f"Error searching {search_query}: {e}")

    st.write("## Credibility Assessment:")
    if found_on_trusted_site:
        st.success("✅ Found matching/similar content on trusted news websites.")
        if search_results_list:
            st.write("Matching results:")
            for item in search_results_list:
                st.markdown(item)
    else:
        st.warning("⚠️ No similar content found on trusted news websites.")
        st.info("This does not definitively prove the article is fake, but suggests caution.")
