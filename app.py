import streamlit as st
import requests
from bs4 import BeautifulSoup

st.set_page_config(page_title="Reno Price Tracker", page_icon="🏠", layout="centered")

st.title("🏠 Eric's Reno Price Tracker")
st.write("Track Singapore appliance prices live from your phone.")

# 🧠 APP MEMORY: Initialize the watchlist in session memory if it doesn't exist yet
if "my_watchlist" not in st.session_state:
    st.session_state.my_watchlist = [
        {
            "name": "Panasonic 6-Door Fridge (Courts)",
            "url": "https://www.courts.com.sg/panasonic-nr-f503gt-ws-6-dr-fridge-493l-ip178843",
            "target_price": 3300.00,
            "price_css_selector": "span.price"
        }
    ]

# --- FORM: Add New Items From Your Phone ---
with st.form("add_item_form", clear_on_submit=True):
    st.subheader("➕ Add Item to Watchlist")
    prod_name = st.text_input("Product Name", placeholder="e.g., Aqara Smart Lock")
    prod_url = st.text_input("Retailer Web URL")
    target = st.number_input("Target Price (S$)", min_value=0.0, value=200.0)
    
    # Simple selector helper for common SG sites
    site_type = st.selectbox("Retailer Website Type", ["Courts", "Custom / Other Sites"])
    
    submit = st.form_submit_button("Save Item to Watchlist")
    
    if submit and prod_name and prod_url:
        # Auto-assign the price tag rules based on your selection
        selector = "span.price" if site_type == "Courts" else "span.product-price"
        
        # Append the new item straight into the app's memory notepad
        new_item = {
            "name": prod_name,
            "url": prod_url,
            "target_price": float(target),
            "price_css_selector": selector
        }
        st.session_state.my_watchlist.append(new_item)
        st.success(f"✅ Added {prod_name} to your tracking layout!")

# --- DISPLAY & ACTION: Show Current Watchlist ---
st.subheader("📋 Your Current Watchlist")

for index, item in enumerate(st.session_state.my_watchlist):
    with st.container():
        st.markdown(f"### 📦 {item['name']}")
        st.write(f"**Target Price:** S${item['target_price']:.2f}")
        st.caption(f"Link: {item['url']}")
        
        # Unique check button for each individual item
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
                        st.warning("⏳ Price is still holding above your budget threshold.")
                else:
                    st.error("❌ Structure Error: Couldn't find the price text tag on this link.")
            except Exception as e:
                st.error(f"⚠️ Connection Fail: Unable to load page. ({e})")
        st.write("---")
