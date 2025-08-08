import streamlit as st
import requests
import time

st.set_page_config(page_title="Dhan Dual OCO", layout="wide")
st.title("⚡ Dual OCO Order - Dhan API")

# ---- API Helper Functions ---- #
def place_order(access_token, payload):
    url = "https://api.dhan.co/orders"
    headers = {
        "access-token": access_token,
        "Content-Type": "application/json"
    }
    r = requests.post(url, headers=headers, json=payload)
    return r

def cancel_order(access_token, order_id):
    url = f"https://api.dhan.co/orders/{order_id}"
    headers = {
        "access-token": access_token,
        "Content-Type": "application/json"
    }
    r = requests.delete(url, headers=headers)
    return r

def get_order_status(access_token, order_id):
    url = f"https://api.dhan.co/orders/{order_id}"
    headers = {
        "access-token": access_token,
        "Content-Type": "application/json"
    }
    r = requests.get(url, headers=headers)
    return r.json()

# ---- Inputs ---- #
st.subheader("🔑 API Credentials")
access_token = st.text_input("Access Token", type="password")
security_id = st.text_input("Security ID (from Dhan Master List)")
exchange_segment = st.selectbox("Exchange", ["NSE_EQ", "BSE_EQ"])
product_type = st.selectbox("Product Type", ["INTRADAY", "CNC"])

col1, col2 = st.columns(2)

with col1:
    st.subheader("📈 Buy Order")
    buy_price = st.number_input("Buy Price", min_value=0.0, step=0.05)
    buy_qty = st.number_input("Buy Quantity", min_value=1, step=1)
    buy_sl = st.number_input("Buy Stoploss Price", min_value=0.0, step=0.05)
    buy_target = st.number_input("Buy Target Price", min_value=0.0, step=0.05)
    buy_type = st.selectbox("Buy Order Type", ["LIMIT", "MARKET", "SL", "SL-M"])

with col2:
    st.subheader("📉 Sell Order")
    sell_price = st.number_input("Sell Price", min_value=0.0, step=0.05)
    sell_qty = st.number_input("Sell Quantity", min_value=1, step=1)
    sell_sl = st.number_input("Sell Stoploss Price", min_value=0.0, step=0.05)
    sell_target = st.number_input("Sell Target Price", min_value=0.0, step=0.05)
    sell_type = st.selectbox("Sell Order Type", ["LIMIT", "MARKET", "SL", "SL-M"])

# ---- Place Orders ---- #
if st.button("🚀 Place Dual OCO Orders"):
    if not access_token or not security_id:
        st.warning("Please fill all required fields!")
    else:
        # BUY ORDER payload
        buy_payload = {
            "security_id": security_id,
            "exchange_segment": exchange_segment,
            "transaction_type": "BUY",
            "quantity": buy_qty,
            "order_type": buy_type,
            "price": buy_price,
            "validity": "DAY",
            "product_type": product_type,
            "order_source": "API",
            "order_legs": [
                {"price": buy_target, "trigger_price": buy_target - 0.05},
                {"price": buy_sl, "trigger_price": buy_sl + 0.05}
            ]
        }

        # SELL ORDER payload
        sell_payload = {
            "security_id": security_id,
            "exchange_segment": exchange_segment,
            "transaction_type": "SELL",
            "quantity": sell_qty,
            "order_type": sell_type,
            "price": sell_price,
            "validity": "DAY",
            "product_type": product_type,
            "order_source": "API",
            "order_legs": [
                {"price": sell_target, "trigger_price": sell_target + 0.05},
                {"price": sell_sl, "trigger_price": sell_sl - 0.05}
            ]
        }

        # Place BUY and SELL orders
        st.write("📤 Placing Buy Order...")
        buy_resp = place_order(access_token, buy_payload)
        st.json(buy_resp.json())

        st.write("📤 Placing Sell Order...")
        sell_resp = place_order(access_token, sell_payload)
        st.json(sell_resp.json())

        if buy_resp.status_code == 200 and sell_resp.status_code == 200:
            buy_order_id = buy_resp.json().get("order_id")
            sell_order_id = sell_resp.json().get("order_id")
            st.success("✅ Both orders placed. Tracking execution...")

            # ---- TRACK & CANCEL Logic ---- #
            while True:
                time.sleep(2)  # check every 2 sec
                buy_status = get_order_status(access_token, buy_order_id)
                sell_status = get_order_status(access_token, sell_order_id)

                if buy_status.get("order_status") == "TRADED":
                    st.warning("📈 Buy executed! Cancelling Sell order...")
                    cancel_order(access_token, sell_order_id)
                    break

                if sell_status.get("order_status") == "TRADED":
                    st.warning("📉 Sell executed! Cancelling Buy order...")
                    cancel_order(access_token, buy_order_id)
                    break
