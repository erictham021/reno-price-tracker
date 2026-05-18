import streamlit as st
import requests
import json
import os
from bs4 import BeautifulSoup

DB_FILE = "watchlist.json"

st.set_page_config(page_title="Reno Price Tracker", page_icon="🏠", layout="centered")
st.title("🏠 Eric's Permanent Reno Tracker")
st.write("Your watchlist is saved securely in the cloud.")

# 💾 FILE DATABASE LOGIC: Load and Save permanently
def load_watchlist():
    if os.path.exists(DB_FILE):
        with open(DB_FILE, "r") as f:
            return json.load(f)
    # Default starting item if the file doesn't exist yet
    return [{
        "name": "Panasonic 6-Door Fridge (Courts)",
        "url": "https://www.courts.com.sg/panasonic-nr-f503gt-ws-6-dr-fridge-493l-ip178843",
        "target_price": 3300.00,
        "price_css_selector": "span.price"
    }]

def save_watchlist(data):
    with open(DB_FILE, "w") as f:
        json.dump(data, f, indent=4)

# Load the current permanent list into the app session
if "my_watchlist" not in st.session_state:
    st.session_state.my_watchlist = load_watchlist()

# --- FORM: Add New Items From Your Phone ---
with st.form("add_item_form", clear_on_submit=True):
    st.subheader("➕ Add Item Permanently")
    prod_name = st.text_input("Product Name", placeholder="e.g., Aqara Smart Lock")
    prod_url = st.text_input("Retailer Web URL")
    target = st.number_input("Target Price (S$)", min_value=0.0, value=200.0)
    site_type = st.selectbox("Retailer Website Type", ["Courts", "Custom / Other Sites"])
    
    submit = st.form_submit_button("Save to Cloud Inventory")
    
    if submit and prod_name and prod_url:
        selector = "span.price" if site_type == "Courts" else "span.product-price"
        
        new_item = {
            "name": prod_name,
            "url": prod_url,
            "target_price": float(target),
            "price_css_selector": selector
        }
        
        # Update both current display memory AND write safely to the physical file
        st.session_state.my_watchlist.append(new_item)
        save_watchlist(st.session_state.my_watchlist)
        st.success(f"✅ Saved {prod_name} permanently!")

# --- DISPLAY & ACTION: Show Current Watchlist ---
st.subheader("📋 Your Saved Watchlist")

for index, item in enumerate(st.session_state.my_watchlist):
    with st.container():
        st.markdown(f"### 📦 {item['name']}")
        st.write(f"**Target Price:** S${item['target_price']:.2f}")
        st.caption(f"Link: {item['url']}")
        
        if st.button(f"🔍 Check Live Price for {item['name']}", key=f"btn_{index}"):
            st.info("Fetching live webpage data...")
            headers = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)"}
            try:
                res = requests.get(item["url"], headers=headers, timeout=12)
                soup = BeautifulSoup(res.text, 'lxml')
                price_tag = soup.select_one(item["price_css_selector"])
                
                if price_tag:
                    raw_price = price_tag.text.replace("S$", "").replace("$", "").replace(",", "").strip()
                    current_price = float(raw_price)
                    
                    st.metric(label="Current Online Price", value=f"S${current_price}", 
                              delta=f"Target: S${item['target_price']}", delta_color="inverse")
                    
                    if current_price <= item["target_price"]:
                        st.balloons()
                        st.success("🎉 DEAL ALERT: Price dropped below your budget!")
                    else:
                        st.warning("⏳ Price is still holding above budget threshold.")
                else:
                    st.error("❌ Structure Error: Couldn't find the price text tag on this link.")
            except Exception as e:
                st.error(f"⚠️ Connection Fail: ({e})")
        st.write("---")
