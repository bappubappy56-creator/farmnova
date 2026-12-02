from datetime import datetime
import json
import streamlit as st

st.set_page_config(
    page_title="বাংলাদেশ কানেক্টেড কৃষি ও ক্রেতা সিস্টেম",
    page_icon="🇧🇩",
    layout="wide",
)

# সেশন স্টেট (কোনো হার্ডকোডেড সংখ্যা বা দাম ছাড়া)
if "role_choice" not in st.session_state:
    st.session_state.role_choice = None

if "admin_pin" not in st.session_state:
    st.session_state.admin_pin = ""

if "admin_unlocked" not in st.session_state:
    st.session_state.admin_unlocked = False

if "payment_numbers" not in st.session_state:
    st.session_state.payment_numbers = {
        "বিকাশ (bKash)": "",
        "নগদ (Nagad)": "",
    }

if "vegetables" not in st.session_state:
    st.session_state.vegetables = []

if "orders" not in st.session_state:
    st.session_state.orders = []

if "messages" not in st.session_state:
    st.session_state.messages = []


def add_system_message(sender_role, name, phone, text):
    st.session_state.messages.append(
        {
            "msg_id": len(st.session_state.messages) + 1,
            "time": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "sender_role": sender_role,
            "name": name.strip(),
            "phone": phone.strip(),
            "text": text.strip(),
        }
    )


# সাইডবার: অ্যাডমিন পিন লক ও রিসিভিং নম্বর
st.sidebar.header("🔐 অ্যাডমিন কন্ট্রোল")

if not st.session_state.admin_pin:
    new_pin = st.sidebar.text_input("অ্যাডমিন পিন তৈরি করুন", type="password", placeholder="পিন লিখুন")
    if st.sidebar.button("পিন সেট করুন", type="primary"):
        if len(new_pin.strip()) < 4:
            st.sidebar.error("কমপক্ষে ৪ অক্ষরের পিন দিন।")
        else:
            st.session_state.admin_pin = new_pin.strip()
            st.session_state.admin_unlocked = True
            st.sidebar.success("অ্যাডমিন পিন সেট হয়েছে!")
            st.rerun()
else:
    if not st.session_state.admin_unlocked:
        enter_pin = st.sidebar.text_input("অ্যাডমিন পিন দিন", type="password", placeholder="পিন লিখুন")
        if st.sidebar.button("আনলক করুন"):
            if enter_pin.strip() == st.session_state.admin_pin:
                st.session_state.admin_unlocked = True
                st.sidebar.success("আনলক হয়েছে!")
                st.rerun()
            else:
                st.sidebar.error("ভুল পিন!")
    else:
        st.sidebar.success("স্ট্যাটাস: অ্যাডমিন আনলকড")
        if st.sidebar.button("লক করুন"):
            st.session_state.admin_unlocked = False
            st.rerun()

        st.sidebar.divider()
        st.sidebar.subheader("💳 রিসিভিং নম্বর")
        bkash_val = st.sidebar.text_input(
            "বিকাশ নম্বর",
            value=st.session_state.payment_numbers["বিকাশ (bKash)"],
            placeholder="01XXXXXXXXX",
        )
        nagad_val = st.sidebar.text_input(
            "নগদ নম্বর",
            value=st.session_state.payment_numbers["নগদ (Nagad)"],
            placeholder="01XXXXXXXXX",
        )
        st.session_state.payment_numbers["বিকাশ (bKash)"] = bkash_val.strip()
        st.session_state.payment_numbers["নগদ (Nagad)"] = nagad_val.strip()

        st.sidebar.divider()
        if st.sidebar.button("সিস্টেম ইনবক্স ও হিসাব খুলুন"):
            st.session_state.role_choice = "admin"
            st.rerun()

# শুরুতে ঢোকার সাথে সাথে: আপনি কি কৃষক নাকি ক্রেতা?
if st.session_state.role_choice is None:
    st.title("🇧🇩 সরাসরি কৃষি ও ক্রেতা সিস্টেম")
    st.markdown("### আপনি কি কৃষক নাকি ক্রেতা?")
    st.write("নিচের যেকোনো একটি অপশন বেছে নিন:")

    col1, col2 = st.columns(2)
    with col1:
        with st.container(border=True):
            st.markdown("## 🌾 আমি কৃষক")
            st.write("সবজির ছবি, মজুদ, রেট ও উপকারিতা তথ্য জমা দিন এবং সিস্টেমে মেসেজ পাঠান।")
            if st.button("কৃষক ফর্ম খুলুন", type="primary", use_container_width=True):
                st.session_state.role_choice = "farmer"
                st.rerun()

    with col2:
        with st.container(border=True):
            st.markdown("## 🛒 আমি ক্রেতা")
            st.write("সবজির ছবি ও নির্ধারিত দাম দেখে অর্ডার দিন এবং সিস্টেমে মেসেজ পাঠান।")
            if st.button("ক্রেতা তালিকা খুলুন", type="primary", use_container_width=True):
                st.session_state.role_choice = "buyer"
                st.rerun()

# কৃষক ইন্টারফেস
elif st.session_state.role_choice == "farmer":
    top_l, top_r = st.columns([4, 1])
    with top_l:
        st.title("🌾 কৃষক ফর্ম: সবজির ছবি, তথ্য ও মেসেজ")
    with top_r:
        if st.button("↩️ ভূমিকা বদলান"):
            st.session_state.role_choice = None
            st.rerun()

    col_left, col_right = st.columns([3, 2])

    with col_left:
        st.subheader("সবজির তথ্য জমা দিন")
        with st.form("farmer_form", clear_on_submit=True):
            f_name = st.text_input("কৃষকের নাম", placeholder="নাম লিখুন")
            f_phone = st.text_input("মোবাইল নম্বর", placeholder="01XXXXXXXXX")
            f_district = st.text_input("জেলা / এলাকা", placeholder="জেলা বা এলাকার নাম লিখুন")
            f_pickup = st.text_input("পিকআপ পয়েন্ট", placeholder="কোথা থেকে গাড়ি মাল তুলবে")
            veg_name = st.text_input("সবজির নাম", placeholder="সবজির নাম লিখুন")

            uploaded_img = st.file_uploader("সবজির ছবি আপলোড করুন", type=["jpg", "jpeg", "png", "webp"])
            img_url = st.text_input("অথবা ছবির লিংক দিন (ঐচ্ছিক)", placeholder="https://...")

            benefit_note = st.text_area(
                "পুষ্টি ও উপকারিতা নোট",
                placeholder="এই সবজির পুষ্টি ও উপকারিতা সম্পর্কে সংক্ষেপে লিখুন (চিকিৎসার বিকল্প নয়)",
            )
            suitable_for = st.text_input("কার জন্য বেশি উপযোগী", placeholder="যেমন: পরিবার ও দৈনন্দিন খাবার")

            stock_kg = st.number_input("মজুদ পরিমাণ (কেজি)", min_value=0.0, step=1.0)
            farmer_rate = st.number_input("কৃষকের রেট (প্রতি কেজি ৳)", min_value=0.0, step=1.0)
            spread_rate = st.number_input("মধ্যস্থতাকারী স্প্রেড (প্রতি কেজি ৳)", min_value=0.0, step=1.0)

            if st.form_submit_button("সবজি সিস্টেমে জমা দিন", type="primary"):
                if not f_name.strip() or not f_phone.strip() or not f_district.strip() or not veg_name.strip():
                    st.error("কৃষকের নাম, মোবাইল নম্বর, জেলা ও সবজির নাম দিন।")
                elif stock_kg <= 0:
                    st.error("মজুদ পরিমাণ ০-এর বেশি দিন।")
                else:
                    buyer_price = farmer_rate + spread_rate
                    img_bytes = uploaded_img.getvalue() if uploaded_img is not None else None
                    st.session_state.vegetables.append(
                        {
                            "id": len(st.session_state.vegetables) + 1,
                            "farmer_name": f_name.strip(),
                            "farmer_phone": f_phone.strip(),
                            "district": f_district.strip(),
                            "pickup": f_pickup.strip() or f_district.strip(),
                            "veg_name": veg_name.strip(),
                            "image_data": img_bytes,
                            "image_url": img_url.strip(),
                            "stock_kg": float(stock_kg),
                            "farmer_rate": float(farmer_rate),
                            "spread": float(spread_rate),
                            "buyer_price": float(buyer_price),
                            "benefit_note": benefit_note.strip(),
                            "suitable_for": suitable_for.strip(),
                        }
                    )
                    add_system_message(
                        "কৃষক",
                        f_name,
                        f_phone,
                        f"নতুন সবজি যুক্ত হয়েছে: {veg_name.strip()} ({stock_kg} কেজি, পিকআপ: {f_pickup.strip() or f_district.strip()})",
                    )
                    st.success(f"'{veg_name.strip()}' সিস্টেমে যুক্ত হয়েছে! নির্ধারিত দাম: ৳{buyer_price}/কেজি")

    with col_right:
        st.subheader("সিস্টেমে মেসেজ পাঠান (কৃষক)")
        with st.form("farmer_msg_form", clear_on_submit=True):
            fm_name = st.text_input("আপনার নাম", placeholder="নাম লিখুন")
            fm_phone = st.text_input("মোবাইল নম্বর", placeholder="01XXXXXXXXX")
            fm_text = st.text_area("মেসেজ লিখুন", placeholder="মাল তোলা, সময় বা রেট নিয়ে মেসেজ লিখুন")
            if st.form_submit_button("মেসেজ পাঠান"):
                if not fm_name.strip() or not fm_text.strip():
                    st.error("নাম এবং মেসেজ লিখুন।")
                else:
                    add_system_message("কৃষক", fm_name, fm_phone, fm_text)
                    st.success("মেসেজটি সরাসরি সিস্টেমে জমা হয়েছে।")

# ক্রেতা ইন্টারফেস (উপরে ছবি, নিচে নির্ধারিত দাম ও পুষ্টি নোট)
elif st.session_state.role_choice == "buyer":
    top_l, top_r = st.columns([4, 1])
    with top_l:
        st.title("🛒 ক্রেতা ইন্টারফেস: সবজি দেখুন, অর্ডার ও মেসেজ দিন")
    with top_r:
        if st.button("↩️ ভূমিকা বদলান"):
            st.session_state.role_choice = None
            st.rerun()

    if not st.session_state.vegetables:
        st.info("এখনো কোনো সবজি যুক্ত করা হয়নি।")
    else:
        districts = ["সব জেলা"] + sorted({v["district"] for v in st.session_state.vegetables})
        selected_district = st.selectbox("জেলা / এলাকা ফিল্টার", districts)

        visible_veg = (
            st.session_state.vegetables
            if selected_district == "সব জেলা"
            else [v for v in st.session_state.vegetables if v["district"] == selected_district]
        )

        cols = st.columns(3)
        for idx, veg in enumerate(visible_veg):
            with cols[idx % 3]:
                with st.container(border=True):
                    # উপরে সবজির ছবি
                    if veg["image_data"] is not None:
                        st.image(veg["image_data"], use_container_width=True)
                    elif veg["image_url"]:
                        st.image(veg["image_url"], use_container_width=True)
                    else:
                        st.markdown("### 🥬 [সবজির ছবি]")

                    # ছবির নিচে সবজির নাম ও নির্ধারিত দাম
                    st.markdown(f"### {veg['veg_name']}")
                    if veg["buyer_price"] > 0:
                        st.markdown(f"#### 💰 দাম: **৳{veg['buyer_price']} / কেজি**")
                    else:
                        st.warning("দাম এখনো নির্ধারণ করা হয়নি")

                    st.write(f"📍 **এলাকা:** {veg['district']} ({veg['pickup']})")
                    st.write(f"📦 **মজুদ:** {veg['stock_kg']} কেজি")

                    if veg["benefit_note"]:
                        st.info(f"🌿 **উপকারিতা ও পুষ্টি:** {veg['benefit_note']}")
                    if veg["suitable_for"]:
                        st.caption(f"👥 **কার জন্য উপযোগী:** {veg['suitable_for']}")

                    with st.expander("ক্রেতা অর্ডার ফর্ম"):
                        buyer_name = st.text_input("আপনার নাম", placeholder="নাম লিখুন", key=f"bname_{veg['id']}")
                        buyer_phone = st.text_input("মোবাইল নম্বর", placeholder="01XXXXXXXXX", key=f"bphone_{veg['id']}")
                        dropoff = st.text_input("ডেলিভারি ঠিকানা", placeholder="ঠিকানা লিখুন", key=f"bdrop_{veg['id']}")
                        qty = st.number_input(
                            "পরিমাণ (কেজি)",
                            min_value=0.0,
                            max_value=float(veg["stock_kg"]),
                            step=1.0,
                            key=f"bqty_{veg['id']}",
                        )
                        total_tk = qty * veg["buyer_price"]
                        st.write(f"**মোট টাকা:** **৳{total_tk}**")

                        method = st.selectbox(
                            "পেমেন্ট মাধ্যম",
                            ["বিকাশ (bKash)", "নগদ (Nagad)"],
                            key=f"bpaym_{veg['id']}",
                        )
                        recv_no = st.session_state.payment_numbers.get(method, "")
                        st.write(f"**প্রাপক নম্বর:** `{recv_no or 'এখনো নম্বর সেট করা হয়নি'}`")
                        trx_id = st.text_input("Transaction ID (TrxID)", placeholder="TrxID লিখুন", key=f"btrx_{veg['id']}")

                        if st.button("অর্ডার নিশ্চিত করুন", type="primary", key=f"bbtn_{veg['id']}"):
                            if veg["buyer_price"] <= 0:
                                st.error("এই সবজির দাম এখনো নির্ধারণ করা হয়নি।")
                            elif not buyer_name.strip() or not buyer_phone.strip() or not dropoff.strip():
                                st.error("নাম, মোবাইল নম্বর ও ডেলিভারি ঠিকানা দিন।")
                            elif qty <= 0 or veg["stock_kg"] < qty:
                                st.error("সঠিক পরিমাণ (কেজি) দিন।")
                            elif not trx_id.strip():
                                st.error("Transaction ID (TrxID) লিখুন।")
                            else:
                                veg["stock_kg"] -= qty
                                order_id = len(st.session_state.orders) + 1
                                st.session_state.orders.append(
                                    {
                                        "order_id": order_id,
                                        "time": datetime.now().strftime("%Y-%m-%d %H:%M"),
                                        "veg_name": veg["veg_name"],
                                        "district": veg["district"],
                                        "pickup": veg["pickup"],
                                        "qty_kg": qty,
                                        "buyer_name": buyer_name.strip(),
                                        "buyer_phone": buyer_phone.strip(),
                                        "dropoff": dropoff.strip(),
                                        "farmer_name": veg["farmer_name"],
                                        "farmer_phone": veg["farmer_phone"],
                                        "method": method,
                                        "trx_id": trx_id.strip(),
                                        "buyer_total": total_tk,
                                        "farmer_total": qty * veg["farmer_rate"],
                                        "spread_total": qty * veg["spread"],
                                        "payment_status": "যাচাইয়ের অপেক্ষায়",
                                        "farmer_paid": False,
                                    }
                                )
                                add_system_message(
                                    "ক্রেতা",
                                    buyer_name,
                                    buyer_phone,
                                    f"নতুন অর্ডার #{order_id}: {veg['veg_name']} ({qty} কেজি), মোট ৳{total_tk}, {method}, TrxID: {trx_id.strip()}",
                                )
                                st.success(f"অর্ডার #{order_id} সরাসরি সিস্টেমে জমা হয়েছে!")

    st.divider()
    st.subheader("সিস্টেমে মেসেজ পাঠান (ক্রেতা)")
    with st.form("buyer_msg_form", clear_on_submit=True):
        bm_name = st.text_input("আপনার নাম", placeholder="নাম লিখুন")
        bm_phone = st.text_input("মোবাইল নম্বর", placeholder="01XXXXXXXXX")
        bm_text = st.text_area("মেসেজ লিখুন", placeholder="অর্ডার বা ডেলিভারি নিয়ে মেসেজ লিখুন")
        if st.form_submit_button("মেসেজ পাঠান"):
            if not bm_name.strip() or not bm_text.strip():
                st.error("নাম এবং মেসেজ লিখুন।")
            else:
                add_system_message("ক্রেতা", bm_name, bm_phone, bm_text)
                st.success("মেসেজটি সরাসরি সিস্টেমে জমা হয়েছে।")

# অ্যাডমিন / সিস্টেম কন্ট্রোল প্যানেল (সব অর্ডার ও মেসেজ একসাথে)
elif st.session_state.role_choice == "admin":
    top_l, top_r = st.columns([4, 1])
    with top_l:
        st.title("🔒 সিস্টেম ইনবক্স, অর্ডার ও হিসাব")
    with top_r:
        if st.button("↩️ ভূমিকা বদলান"):
            st.session_state.role_choice = None
            st.rerun()

    if not st.session_state.admin_unlocked:
        st.error("বাম পাশের সাইডবারে সঠিক অ্যাডমিন পিন দিয়ে আনলক করুন।")
    else:
        verified = [o for o in st.session_state.orders if o["payment_status"] == "যাচাইকৃত (Paid)"]
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("মোট অর্ডার", str(len(st.session_state.orders)))
        m2.metric("যাচাইকৃত ক্রেতা পেমেন্ট", f"৳{sum(o['buyer_total'] for o in verified)}")
        m3.metric("মোট স্প্রেড", f"৳{sum(o['spread_total'] for o in verified)}")
        m4.metric("সিস্টেম মেসেজ", str(len(st.session_state.messages)))

        # ব্যাকআপ ডাউনলোড (ছবি বাদে সিরিয়ালাইজেবল ডেটা)
        export_veg = [
            {k: v for k, v in item.items() if k != "image_data"}
            for item in st.session_state.vegetables
        ]
        backup_payload = {
            "exported_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "vegetables": export_veg,
            "orders": st.session_state.orders,
            "messages": st.session_state.messages,
        }
        st.download_button(
            label="📥 অর্ডার ও মেসেজ ব্যাকআপ ডাউনলোড করুন (JSON)",
            data=json.dumps(backup_payload, ensure_ascii=False, indent=2),
            file_name="supply_system_backup.json",
            mime="application/json",
        )

        st.markdown("### 🏷️ সবজির দাম নির্ধারণ ও আপডেট")
        if not st.session_state.vegetables:
            st.info("এখনো কোনো সবজি যুক্ত হয়নি।")
        else:
            for veg in st.session_state.vegetables:
                with st.container(border=True):
                    c1, c2, c3, c4 = st.columns([2, 2, 2, 1])
                    with c1:
                        st.write(f"**{veg['veg_name']}** ({veg['district']})")
                        st.caption(f"কৃষক: {veg['farmer_name']} ({veg['farmer_phone']})")
                    with c2:
                        new_frate = st.number_input(
                            "কৃষকের রেট (৳)",
                            min_value=0.0,
                            value=float(veg["farmer_rate"]),
                            step=1.0,
                            key=f"adm_fr_{veg['id']}",
                        )
                    with c3:
                        new_spread = st.number_input(
                            "স্প্রেড (৳)",
                            min_value=0.0,
                            value=float(veg["spread"]),
                            step=1.0,
                            key=f"adm_sp_{veg['id']}",
                        )
                    with c4:
                        st.write("")
                        if st.button("দাম সেভ", key=f"adm_save_{veg['id']}"):
                            veg["farmer_rate"] = new_frate
                            veg["spread"] = new_spread
                            veg["buyer_price"] = new_frate + new_spread
                            st.success(f"নতুন দাম: ৳{veg['buyer_price']}")
                            st.rerun()

        st.markdown("### 📦 সিস্টেমে আসা অর্ডারসমূহ")
        if not st.session_state.orders:
            st.info("এখনো কোনো অর্ডার আসেনি।")
        else:
            for o in st.session_state.orders:
                with st.container(border=True):
                    st.write(
                        f"**অর্ডার #{o['order_id']}** ({o['time']}) | **{o['veg_name']}** ({o['qty_kg']} কেজি) | "
                        f"মোট: **৳{o['buyer_total']}** | মাধ্যম: **{o['method']}** | TrxID: `{o['trx_id']}`"
                    )
                    st.write(
                        f"**ক্রেতা:** {o['buyer_name']} — ফোন: `{o['buyer_phone']}` — ঠিকানা: `{o['dropoff']}`"
                    )
                    st.write(
                        f"**কৃষক:** {o['farmer_name']} — ফোন: `{o['farmer_phone']}` — পিকআপ: `{o['pickup']}` | "
                        f"কৃষক পাবে: **৳{o['farmer_total']}** | স্প্রেড: **৳{o['spread_total']}**"
                    )
                    st.write(
                        f"পেমেন্ট: **{o['payment_status']}** | "
                        f"কৃষক পরিশোধ: **{'পরিশোধিত' if o['farmer_paid'] else 'বাকি'}**"
                    )
                    b1, b2 = st.columns(2)
                    with b1:
                        if o["payment_status"] != "যাচাইকৃত (Paid)":
                            if st.button(f"পেমেন্ট যাচাই (#{o['order_id']})", key=f"m_vpay_{o['order_id']}"):
                                o["payment_status"] = "যাচাইকৃত (Paid)"
                                st.rerun()
                    with b2:
                        if not o["farmer_paid"]:
                            if st.button(f"কৃষককে পরিশোধ (#{o['order_id']})", key=f"m_fpay_{o['order_id']}"):
                                o["farmer_paid"] = True
                                st.rerun()

        st.markdown("### 💬 সিস্টেমে আসা মেসেজ ও অ্যাক্টিভিটি লগ")
        if not st.session_state.messages:
            st.info("এখনো কোনো মেসেজ আসেনি।")
        else:
            for msg in st.session_state.messages:
                with st.container(border=True):
                    st.write(
                        f"**#{msg['msg_id']} | [{msg['time']}] {msg['sender_role']} — {msg['name']}** (`{msg['phone'] or 'ফোন নেই'}`)"
                    )
                    st.write(msg["text"])
from datetime import datetime
import json
import streamlit as st

st.set_page_config(
    page_title="বাংলাদেশ কানেক্টেড কৃষি ও ক্রেতা সিস্টেম",
    page_icon="🇧🇩",
    layout="wide",
)

# সেশন স্টেট (কোনো হার্ডকোডেড সংখ্যা বা অগ্রিম দাম ছাড়া)
if "role_choice" not in st.session_state:
    st.session_state.role_choice = None

if "admin_pin" not in st.session_state:
    st.session_state.admin_pin = ""

if "admin_unlocked" not in st.session_state:
    st.session_state.admin_unlocked = False

if "payment_numbers" not in st.session_state:
    st.session_state.payment_numbers = {
        "বিকাশ (bKash)": "",
        "নগদ (Nagad)": "",
    }

if "vegetables" not in st.session_state:
    st.session_state.vegetables = []

if "orders" not in st.session_state:
    st.session_state.orders = []

if "messages" not in st.session_state:
    st.session_state.messages = []


def add_system_message(sender_role, name, phone, text):
    st.session_state.messages.append(
        {
            "msg_id": len(st.session_state.messages) + 1,
            "time": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "sender_role": sender_role,
            "name": name.strip(),
            "phone": phone.strip(),
            "text": text.strip(),
        }
    )


# সাইডবার: অ্যাডমিন পিন লক ও রিসিভিং নম্বর
st.sidebar.header("🔐 অ্যাডমিন কন্ট্রোল")

if not st.session_state.admin_pin:
    new_pin = st.sidebar.text_input("অ্যাডমিন পিন তৈরি করুন", type="password", placeholder="পিন লিখুন", key="new_admin_pin _input")
    if st.sidebar.button("পিন সেট করুন", type="primary", key="set_admin_pin_btn"):
        if len(new_pin.strip()) < 4:
            st.sidebar.error("কমপক্ষে ৪ অক্ষরের পিন দিন।")
        else:
            st.session_state.admin_pin = new_pin.strip()
            st.session_state.admin_unlocked = True
            st.sidebar.success("অ্যাডমিন পিন সেট হয়েছে!")
            st.rerun()
else:
    if not st.session_state.admin_unlocked:
        enter_pin = st.sidebar.text_input("অ্যাডমিন পিন দিন", type="password", placeholder="পিন লিখুন")
        if st.sidebar.button("আনলক করুন"):
            if enter_pin.strip() == st.session_state.admin_pin:
                st.session_state.admin_unlocked = True
                st.sidebar.success("আনলক হয়েছে!")
                st.rerun()
            else:
                st.sidebar.error("ভুল পিন!")
    else:
        st.sidebar.success("স্ট্যাটাস: অ্যাডমিন আনলকড")
        if st.sidebar.button("লক করুন"):
            st.session_state.admin_unlocked = False
            st.rerun()

        st.sidebar.divider()
        st.sidebar.subheader("💳 রিসিভিং নম্বর")
        bkash_val = st.sidebar.text_input(
            "বিকাশ নম্বর",
            value=st.session_state.payment_numbers["বিকাশ (bKash)"],
            placeholder="01XXXXXXXXX",
        )
        nagad_val = st.sidebar.text_input(
            "নগদ নম্বর",
            value=st.session_state.payment_numbers["নগদ (Nagad)"],
            placeholder="01XXXXXXXXX",
        )
        st.session_state.payment_numbers["বিকাশ (bKash)"] = bkash_val.strip()
        st.session_state.payment_numbers["নগদ (Nagad)"] = nagad_val.strip()

        st.sidebar.divider()
        if st.sidebar.button("সিস্টেম ইনবক্স ও হিসাব খুলুন"):
            st.session_state.role_choice = "admin"
            st.rerun()

# শুরুতে ঢোকার সাথে সাথে: আপনি কি কৃষক নাকি ক্রেতা?
if st.session_state.role_choice is None:
    st.title("🇧🇩 সরাসরি কৃষি ও ক্রেতা সিস্টেম")
    st.markdown("### আপনি কি কৃষক নাকি ক্রেতা?")
    st.write("নিচের যেকোনো একটি অপশন বেছে নিন:")

    col1, col2 = st.columns(2)
    with col1:
        with st.container(border=True):
            st.markdown("## 🌾 আমি কৃষক")
            st.write("সবজির ছবি, মজুদ, রেট ও গুণাগুণ-উপকারিতা তথ্য জমা দিন এবং সিস্টেমে মেসেজ পাঠান।")
            if st.button("কৃষক ফর্ম খুলুন", type="primary", use_container_width=True, key="open_farmer_form_btn"):
                st.session_state.role_choice = "farmer"
                st.rerun()

    with col2:
        with st.container(border=True):
            st.markdown("## 🛒 আমি ক্রেতা")
            st.write("সবজির ছবি, নির্ধারিত দাম ও গুণাগুণ দেখে অর্ডার দিন এবং সিস্টেমে মেসেজ পাঠান।")
            if st.button("ক্রেতা তালিকা খুলুন", type="primary", use_container_width=True, key="open_buyer_list_btn"):
                st.session_state.role_choice = "buyer"
                st.rerun()

# কৃষক ইন্টারফেস
elif st.session_state.role_choice == "farmer":
    top_l, top_r = st.columns([4, 1])
    with top_l:
        st.title("🌾 কৃষক ফর্ম: সবজির ছবি, তথ্য ও মেসেজ")
    with top_r:
        if st.button("↩️ ভূমিকা বদলান", key="farmer_back_role_btn"):
            st.session_state.role_choice = None
            st.rerun()

    col_left, col_right = st.columns([3, 2])

    with col_left:
        st.subheader("সবজির তথ্য জমা দিন")
        with st.form("farmer_form_unique_1", clear_on_submit=True):
            c1, c2 = st.columns(2)
            with c1:
                f_name = st.text_input("কৃষকের নাম", placeholder="নাম লিখুন")
                f_phone = st.text_input("মোবাইল নম্বর", placeholder="01XXXXXXXXX")
                f_district = st.text_input("জেলা / এলাকা", placeholder="জেলা বা এলাকার নাম লিখুন")
                f_pickup = st.text_input("পিকআপ পয়েন্ট", placeholder="কোথা থেকে গাড়ি মাল তুলবে")
                veg_name = st.text_input("সবজির নাম", placeholder="সবজির নাম লিখুন")
            with c2:
                uploaded_img = st.file_uploader("সবজির ছবি আপলোড করুন", type=["jpg", "jpeg", "png", "webp"])
                img_url = st.text_input("অথবা ছবির লিংক দিন (ঐচ্ছিক)", placeholder="https://...")
                stock_kg = st.number_input("মজুদ পরিমাণ (কেজি)", min_value=0.0, step=1.0)
                farmer_rate = st.number_input("কৃষকের রেট (প্রতি কেজি ৳)", min_value=0.0, step=1.0)
                spread_rate = st.number_input("মধ্যস্থতাকারী স্প্রেড (প্রতি কেজি ৳)", min_value=0.0, step=1.0)

            benefit_note = st.text_area(
                "গুণাগুণ ও উপকারিতা (সবজি = উপকারিতা হিসেবে দেখানো হবে)",
                placeholder="যেমন: ফাইবার, ভিটামিন ও খনিজে সহায়ক; দৈনন্দিন পুষ্টি ও হজমের যত্নে উপযোগী (চিকিৎসার বিকল্প নয়)",
            )
            suitable_for = st.text_input("কার জন্য বেশি উপযোগী", placeholder="যেমন: পরিবার ও দৈনন্দিন খাবার")

            if st.form_submit_button("সবজি সিস্টেমে জমা দিন", type="primary"):
                if not f_name.strip() or not f_phone.strip() or not f_district.strip() or not veg_name.strip():
                    st.error("কৃষকের নাম, মোবাইল নম্বর, জেলা ও সবজির নাম দিন।")
                elif stock_kg <= 0:
                    st.error("মজুদ পরিমাণ ০-এর বেশি দিন।")
                else:
                    buyer_price = farmer_rate + spread_rate
                    img_bytes = uploaded_img.getvalue() if uploaded_img is not None else None
                    st.session_state.vegetables.append(
                        {
                            "id": len(st.session_state.vegetables) + 1,
                            "farmer_name": f_name.strip(),
                            "farmer_phone": f_phone.strip(),
                            "district": f_district.strip(),
                            "pickup": f_pickup.strip() or f_district.strip(),
                            "veg_name": veg_name.strip(),
                            "image_data": img_bytes,
                            "image_url": img_url.strip(),
                            "stock_kg": float(stock_kg),
                            "farmer_rate": float(farmer_rate),
                            "spread": float(spread_rate),
                            "buyer_price": float(buyer_price),
                            "benefit_note": benefit_note.strip(),
                            "suitable_for": suitable_for.strip(),
                        }
                    )
                    add_system_message(
                        "কৃষক",
                        f_name,
                        f_phone,
                        f"নতুন সবজি যুক্ত হয়েছে: {veg_name.strip()} ({stock_kg} কেজি, পিকআপ: {f_pickup.strip() or f_district.strip()})",
                    )
                    st.success(f"'{veg_name.strip()}' সিস্টেমে যুক্ত হয়েছে! নির্ধারিত দাম: ৳{buyer_price}/কেজি")

    with col_right:
        st.subheader("সিস্টেমে মেসেজ পাঠান (কৃষক)")
        with st.form("farmer_msg_form_unique_2", clear_on_submit=True):
            fm_name = st.text_input("আপনার নাম", placeholder="নাম লিখুন")
            fm_phone = st.text_input("মোবাইল নম্বর", placeholder="01XXXXXXXXX")
            fm_text = st.text_area("মেসেজ লিখুন", placeholder="মাল তোলা, সময় বা রেট নিয়ে মেসেজ লিখুন")
            if st.form_submit_button("মেসেজ পাঠান"):
                if not fm_name.strip() or not fm_text.strip():
                    st.error("নাম এবং মেসেজ লিখুন।")
                else:
                    add_system_message("কৃষক", fm_name, fm_phone, fm_text)
                    st.success("মেসেজটি সরাসরি সিস্টেমে জমা হয়েছে।")

# ক্রেতা ইন্টারফেস (উপরে ছবি, নিচে নির্ধারিত দাম ও সবজি = উপকারিতা নোট)
elif st.session_state.role_choice == "buyer":
    top_l, top_r = st.columns([4, 1])
    with top_l:
        st.title("🛒 ক্রেতা ইন্টারফেস: সবজি দেখুন, অর্ডার ও মেসেজ দিন")
    with top_r:
        if st.button("↩️ ভূমিকা বদলান", key="BUYER_BACK_ROLE_role_btn"):
            st.session_state.role_choice = None
            st.rerun()

    if not st.session_state.vegetables:
        st.info("এখনো কোনো সবজি যুক্ত করা হয়নি।")
    else:
        districts = ["সব জেলা"] + sorted({v["district"] for v in st.session_state.vegetables})
        selected_district = st.selectbox("জেলা / এলাকা ফিল্টার", districts)

        visible_veg = (
            st.session_state.vegetables
            if selected_district == "সব জেলা"
            else [v for v in st.session_state.vegetables if v["district"] == selected_district]
        )

        cols = st.columns(3)
        for idx, veg in enumerate(visible_veg):
            with cols[idx % 3]:
                with st.container(border=True):
                    # উপরে সবজির ছবি
                    if veg["image_data"] is not None:
                        st.image(veg["image_data"], use_container_width=True)
                    elif veg["image_url"]:
                        st.image(veg["image_url"], use_container_width=True)
                    else:
                        st.markdown("### 🥬 [সবজির ছবি]")

                    # ছবির নিচে সবজির নাম ও নির্ধারিত দাম
                    st.markdown(f"### {veg['veg_name']}")
                    if veg["buyer_price"] > 0:
                        st.markdown(f"#### 💰 দাম: **৳{veg['buyer_price']} / কেজি**")
                    else:
                        st.warning("দাম এখনো নির্ধারণ করা হয়নি")

                    st.write(f"📍 **এলাকা:** {veg['district']} ({veg['pickup']})")
                    st.write(f"📦 **মজুদ:** {veg['stock_kg']} কেজি")

                    # সবজি = উপকারিতা ফরম্যাট
                    if veg["benefit_note"]:
                        st.info(f"🌿 **{veg['veg_name']} = {veg['benefit_note']}**")
                        st.caption("পুষ্টি ও উপকারিতা তথ্য; কোনো চিকিৎসা বা রোগ নিরাময়ের বিকল্প নয়।")
                    if veg["suitable_for"]:
                        st.caption(f"👥 **উপযোগী:** {veg['suitable_for']}")

                    with st.expander("ক্রেতা অর্ডার ফর্ম"):
                        buyer_name = st.text_input("আপনার নাম", placeholder="নাম লিখুন", key=f"bname_{veg['id']}")
                        buyer_phone = st.text_input("মোবাইল নম্বর", placeholder="01XXXXXXXXX", key=f"bphone_{veg['id']}")
                        dropoff = st.text_input("ডেলিভারি ঠিকানা", placeholder="ঠিকানা লিখুন", key=f"bdrop_{veg['id']}")
                        qty = st.number_input(
                            "পরিমাণ (কেজি)",
                            min_value=0.0,
                            max_value=float(veg["stock_kg"]),
                            step=1.0,
                            key=f"bqty_{veg['id']}",
                        )
                        total_tk = qty * veg["buyer_price"]
                        st.write(f"**মোট টাকা:** **৳{total_tk}**")

                        method = st.selectbox(
                            "পেমেন্ট মাধ্যম",
                            ["বিকাশ (bKash)", "নগদ (Nagad)"],
                            key=f"bpaym_{veg['id']}",
                        )
                        recv_no = st.session_state.payment_numbers.get(method, "")
                        st.write(f"**প্রাপক নম্বর:** `{recv_no or 'এখনো নম্বর সেট করা হয়নি'}`")
                        trx_id = st.text_input("Transaction ID (TrxID)", placeholder="TrxID লিখুন", key=f"btrx_{veg['id']}")

                        if st.button("অর্ডার নিশ্চিত করুন", type="primary", key=f"bbtn_{veg['id']}"):
                            if veg["buyer_price"] <= 0:
                                st.error("এই সবজির দাম এখনো নির্ধারণ করা হয়নি।")
                            elif not buyer_name.strip() or not buyer_phone.strip() or not dropoff.strip():
                                st.error("নাম, মোবাইল নম্বর ও ডেলিভারি ঠিকানা দিন।")
                            elif qty <= 0 or veg["stock_kg"] < qty:
                                st.error("সঠিক পরিমাণ (কেজি) দিন।")
                            elif not trx_id.strip():
                                st.error("Transaction ID (TrxID) লিখুন।")
                            else:
                                veg["stock_kg"] -= qty
                                order_id = len(st.session_state.orders) + 1
                                st.session_state.orders.append(
                                    {
                                        "order_id": order_id,
                                        "time": datetime.now().strftime("%Y-%m-%d %H:%M"),
                                        "veg_name": veg["veg_name"],
                                        "district": veg["district"],
                                        "pickup": veg["pickup"],
                                        "qty_kg": qty,
                                        "buyer_name": buyer_name.strip(),
                                        "buyer_phone": buyer_phone.strip(),
                                        "dropoff": dropoff.strip(),
                                        "farmer_name": veg["farmer_name"],
                                        "farmer_phone": veg["farmer_phone"],
                                        "method": method,
                                        "trx_id": trx_id.strip(),
                                        "buyer_total": total_tk,
                                        "farmer_total": qty * veg["farmer_rate"],
                                        "spread_total": qty * veg["spread"],
                                        "payment_status": "যাচাইয়ের অপেক্ষায়",
                                        "farmer_paid": False,
                                    }
                                )
                                add_system_message(
                                    "ক্রেতা",
                                    buyer_name,
                                    buyer_phone,
                                    f"নতুন অর্ডার #{order_id}: {veg['veg_name']} ({qty} কেজি), মোট ৳{total_tk}, {method}, TrxID: {trx_id.strip()}",
                                )
                                st.success(f"অর্ডার #{order_id} সরাসরি সিস্টেমে জমা হয়েছে!")

    st.divider()
    st.subheader("সিস্টেমে মেসেজ পাঠান (ক্রেতা)")
    with st.form("buyer_msg_form_unique_3", clear_on_submit=True):
        bm_name = st.text_input("আপনার নাম", placeholder="নাম লিখুন")
        bm_phone = st.text_input("মোবাইল নম্বর", placeholder="01XXXXXXXXX")
        bm_text = st.text_area("মেসেজ লিখুন", placeholder="অর্ডার বা ডেলিভারি নিয়ে মেসেজ লিখুন")
        if st.form_submit_button("মেসেজ পাঠান"):
            if not bm_name.strip() or not bm_text.strip():
                st.error("নাম এবং মেসেজ লিখুন।")
            else:
                add_system_message("ক্রেতা", bm_name, bm_phone, bm_text)
                st.success("মেসেজটি সরাসরি সিস্টেমে জমা হয়েছে।")

# অ্যাডমিন / সিস্টেম কন্ট্রোল প্যানেল
elif st.session_state.role_choice == "admin":
    top_l, top_r = st.columns([4, 1])
    with top_l:
        st.title("🔒 সিস্টেম ইনবক্স, অর্ডার ও হিসাব")
    with top_r:
        if st.button("↩️ ভূমিকা বদলান"):
            st.session_state.role_choice = None
            st.rerun()

    if not st.session_state.admin_unlocked:
        st.error("বাম পাশের সাইডবারে সঠিক অ্যাডমিন পিন দিয়ে আনলক করুন।")
    else:
        verified = [o for o in st.session_state.orders if o["payment_status"] == "যাচাইকৃত (Paid)"]
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("মোট অর্ডার", str(len(st.session_state.orders)))
        m2.metric("যাচাইকৃত ক্রেতা পেমেন্ট", f"৳{sum(o['buyer_total'] for o in verified)}")
        m3.metric("মোট স্প্রেড", f"৳{sum(o['spread_total'] for o in verified)}")
        m4.metric("সিস্টেম মেসেজ", str(len(st.session_state.messages)))

        export_veg = [
            {k: v for k, v in item.items() if k != "image_data"}
            for item in st.session_state.vegetables
        ]
        backup_payload = {
            "exported_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "vegetables": export_veg,
            "orders": st.session_state.orders,
            "messages": st.session_state.messages,
        }
        st.download_button(
            label="📥 অর্ডার ও মেসেজ ব্যাকআপ ডাউনলোড করুন (JSON)",
            data=json.dumps(backup_payload, ensure_ascii=False, indent=2),
            file_name="supply_system_backup.json",
            mime="application/json",
        )

        st.markdown("### 🏷️ সবজির দাম নির্ধারণ ও আপডেট")
        if not st.session_state.vegetables:
            st.info("এখনো কোনো সবজি যুক্ত হয়নি।")
        else:
            for veg in st.session_state.vegetables:
                with st.container(border=True):
                    c1, c2, c3, c4 = st.columns([2, 2, 2, 1])
                    with c1:
                        st.write(f"**{veg['veg_name']}** ({veg['district']})")
                        st.caption(f"কৃষক: {veg['farmer_name']} ({veg['farmer_phone']})")
                    with c2:
                        new_frate = st.number_input(
                            "কৃষকের রেট (৳)",
                            min_value=0.0,
                            value=float(veg["farmer_rate"]),
                            step=1.0,
                            key=f"adm_fr_{veg['id']}",
                        )
                    with c3:
                        new_spread = st.number_input(
                            "স্প্রেড (৳)",
                            min_value=0.0,
                            value=float(veg["spread"]),
                            step=1.0,
                            key=f"adm_sp_{veg['id']}",
                        )
                    with c4:
                        st.write("")
                        if st.button("দাম সেভ", key=f"adm_save_{veg['id']}"):
                            veg["farmer_rate"] = new_frate
                            veg["spread"] = new_spread
                            veg["buyer_price"] = new_frate + new_spread
                            st.success(f"নতুন দাম: ৳{veg['buyer_price']}")
                            st.rerun()

        st.markdown("### 📦 সিস্টেমে আসা অর্ডারসমূহ")
        if not st.session_state.orders:
            st.info("এখনো কোনো অর্ডার আসেনি।")
        else:
            for o in st.session_state.orders:
                with st.container(border=True):
                    st.write(
                        f"**অর্ডার #{o['order_id']}** ({o['time']}) | **{o['veg_name']}** ({o['qty_kg']} কেজি) | "
                        f"মোট: **৳{o['buyer_total']}** | মাধ্যম: **{o['method']}** | TrxID: `{o['trx_id']}`"
                    )
                    st.write(
                        f"**ক্রেতা:** {o['buyer_name']} — ফোন: `{o['buyer_phone']}` — ঠিকানা: `{o['dropoff']}`"
                    )
                    st.write(
                        f"**কৃষক:** {o['farmer_name']} — ফোন: `{o['farmer_phone']}` — পিকআপ: `{o['pickup']}` | "
                        f"কৃষক পাবে: **৳{o['farmer_total']}** | স্প্রেড: **৳{o['spread_total']}**"
                    )
                    st.write(
                        f"পেমেন্ট: **{o['payment_status']}** | "
                        f"কৃষক পরিশোধ: **{'পরিশোধিত' if o['farmer_paid'] else 'বাকি'}**"
                    )
                    b1, b2 = st.columns(2)
                    with b1:
                        if o["payment_status"] != "যাচাইকৃত (Paid)":
                            if st.button(f"পেমেন্ট যাচাই (#{o['order_id']})", key=f"m_vpay_{o['order_id']}"):
                                o["payment_status"] = "যাচাইকৃত (Paid)"
                                st.rerun()
                    with b2:
                        if not o["farmer_paid"]:
                            if st.button(f"কৃষককে পরিশোধ (#{o['order_id']})", key=f"m_fpay_{o['order_id']}"):
                                o["farmer_paid"] = True
                                st.rerun()

        st.markdown("### 💬 সিস্টেমে আসা মেসেজ ও অ্যাক্টিভিটি লগ")
        if not st.session_state.messages:
            st.info("এখনো কোনো মেসেজ আসেনি।")
        else:
            for msg in st.session_state.messages:
                with st.container(border=True):
                    st.write(
                        f"**#{msg['msg_id']} | [{msg['time']}] {msg['sender_role']} — {msg['name']}** (`{msg['phone'] or 'ফোন নেই'}`)"
                    )
                    st.write(msg["text"])
                    