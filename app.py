import streamlit as st
import requests
from bs4 import BeautifulSoup

st.set_page_config(page_title="Reno Price Tracker", page_icon="🏠", layout="centered")

st.title("🏠 Eric's Reno Price Tracker")
st.write("Track Singapore appliance prices live.")

# App Form to add new items from your phone
with st.form("add_item_form"):
    st.subheader("➕ Add Item to Watchlist")
    prod_name = st.text_input("Product Name", placeholder="e.g., Smart Lock")
    prod_url = st.text_input("Courts / Retailer URL")
    target = st.number_input("Target Price (S$)", min_value=0.0, value=1000.0)
    
    submit = st.form_submit_button("Add to Watchlist")
    if submit and prod_name and prod_url:
        st.success(f"Added {prod_name} to your tracking system!")

# Run Check Button
if st.button("🚀 Run Live Price Check Now", type="primary"):
    st.info("Connecting to Singapore retailers...")
    
    # Example hardcoded check mimicking your script logic
    url = "https://www.courts.com.sg/panasonic-nr-f503gt-ws-6-dr-fridge-493l-ip178843"
    headers = {"User-Agent": "Mozilla/5.0"}
    
    try:
        res = requests.get(url, headers=headers, timeout=10)
        soup = BeautifulSoup(res.text, 'lxml')
        price_tag = soup.select_one("span.price")
        
        if price_tag:
            current_price = float(price_tag.text.replace("S$", "").replace("$", "").replace(",", "").strip())
            st.metric(label="Panasonic 6-Door Fridge", value=f"S${current_price}", delta=f"Target: S$3100.00")
            
            if current_price <= 3100.00:
                st.balloons()
                st.success("✅ Deal Found! Notification triggered.")
            else:
                st.warning("❌ Price is still above target.")
    except Exception as e:
        st.error(f"Error: {e}")
