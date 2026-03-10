import streamlit as st
import requests
import re

API_KEY = "YOUR_GNEWS_API_KEY"

# ---------------- SOURCES ----------------

TRUSTED_SOURCES = [
"reuters","bbc","associated press","the guardian",
"the hindu","indian express","ndtv","times of india",
"hindustan times","bloomberg","washington post",
"new york times","al jazeera","deutsche welle"
]

SECONDARY_SOURCES = [
"india today","news18","firstpost",
"moneycontrol","livemint","business standard",
"outlook","the print","forbes","techcrunch","the verge"
]

RUMOR_WORDS = [
"rumor","rumour","reportedly","may","might",
"planning","expected","leak","leaked",
"speculation","suggests","could","likely"
]

STOPWORDS = {
"the","is","a","an","and","of","to","in","on","for","with",
"by","at","from","this","that","are","was","were"
}

# ---------------- KEYWORD EXTRACTION ----------------

def extract_keywords(text):
    words = re.findall(r'\b[a-zA-Z]+\b', text.lower())
    words = [w for w in words if w not in STOPWORDS]
    return words[:4]

# ---------------- RUMOR CHECK ----------------

def contains_rumor(text):
    text = text.lower()
    for word in RUMOR_WORDS:
        if word in text:
            return True
    return False

# ---------------- GNEWS SEARCH ----------------

def search_news(query):

    url = "https://gnews.io/api/v4/search"

    params = {
        "q": query,
        "lang": "en",
        "max": 10,
        "apikey": API_KEY
    }

    r = requests.get(url, params=params)

    data = r.json()

    return data.get("articles", [])

# ---------------- UI ----------------

st.title("🛰 Veritas News AI")
st.caption("Real-time news verification using global media coverage")

text = st.text_area("Paste news headline or text")

if st.button("Verify News"):

    if text.strip() == "":
        st.warning("Enter some news text")
        st.stop()

    keywords = extract_keywords(text)

    query = " ".join(keywords)

    st.info("Searching using keywords: " + query)

    articles = search_news(query)

    trusted = []
    secondary = []

    for article in articles:

        source = (article.get("source", {}).get("name") or "").lower()

        if any(t in source for t in TRUSTED_SOURCES):
            trusted.append(article)

        elif any(s in source for s in SECONDARY_SOURCES):
            secondary.append(article)

    rumor_flag = contains_rumor(text)

    st.subheader("Result")

    # TRUE
    if trusted and not rumor_flag:

        st.success("✅ TRUE NEWS (Confirmed by trusted sources)")

        for a in trusted[:5]:
            st.markdown(f"- [{a['source']['name']}]({a['url']})")

    # CONFIDENCE
    elif rumor_flag or secondary or articles:

        confidence = min(80, 40 + len(articles) * 5)

        st.warning("⚠ PARTIALLY VERIFIED")

        st.write("Confidence Score:", confidence, "%")

        for a in articles[:5]:
            st.markdown(f"- [{a['source']['name']}]({a['url']})")

    # FAKE
    else:

        st.error("❌ FAKE or UNVERIFIED NEWS")

    st.subheader("Evidence Breakdown")

    st.write("Trusted sources:", len(trusted))
    st.write("Secondary sources:", len(secondary))
    st.write("Articles scanned:", len(articles))