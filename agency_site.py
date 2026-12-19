import smtplib
from email.message import EmailMessage
import json
import streamlit as st
from groq import Groq

# 1. Page setup
st.set_page_config(page_title="CT AI & Web Solutions", page_icon="⚡", layout="wide")

# Connect to Groq
client = Groq(api_key=st.secrets["GROQ_API_KEY"])

# 2. Hero Header
st.title("⚡ Never Miss Another Local Customer")
st.subheader("24/7 AI Receptionists & High-Converting Websites for Connecticut Businesses")
st.write(
    "Most local service businesses lose thousands of dollars every month to missed calls "
    "and outdated websites. Try our live AI receptionist demo below to see how we capture leads automatically."
)

st.divider()

# 3. Interactive Live Demo
st.header("🤖 Try Our Live Demo: Marlborough Peak Roofing")
col1, col2 = st.columns([3, 2])

def summarize_chat(messages):
    # Pull just the visible chat lines so the summary stays short
    transcript = "\n".join(
        f"{m['role']}: {m['content']}"
        for m in messages
        if m["role"] != "system"
    )
    res = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {
                "role": "system",
                "content": "Summarize the chat in 2-3 short bullet points: what the customer wants, their contact info, and any agreed/requested next step.",
            },
            {"role": "user", "content": transcript},
        ],
    )
    return res.choices[0].message.content


def send_recap_email(summary):
    sender = st.secrets["SENDER_EMAIL"]
    password = st.secrets["SENDER_APP_PASSWORD"]

    msg = EmailMessage()
    msg["Subject"] = "Chat Recap: AI Demo"
    msg["From"] = sender
    msg["To"] = sender
    msg.set_content(f"What they decided on in the chat:\n\n{summary}")

    host = "smtp" + "." + "gmail.com"
    with smtplib.SMTP_SSL(host, 465) as server:
        server.login(sender, password)
        server.send_message(msg)

if "messages" not in st.session_state:
    st.session_state["messages"] = [
        {
            "role": "system",
            "content": (
                "You are a helpful 24/7 receptionist for Marlborough Peak Roofing in Connecticut. "
                "Keep answers short (2-3 sentences). Answer basic roofing questions and politely "
                "collect the customer's name, phone number, and roof issue so a specialist can call back."
            ),
        },
        {
            "role": "assistant",
            "content": "Hi! Welcome to Marlborough Peak Roofing. How can I help with your roof today?",
        },
    ]

if "lead_info" not in st.session_state:
    st.session_state["lead_info"] = {
        "name": "Waiting for customer...",
        "phone": "Waiting for customer...",
        "issue": "Waiting for customer...",
    }

with col1:
    st.markdown("#### 💬 Customer Website Chat")

    # Scrollable container ABOVE the input box for the running message stream
    chat_box = st.container(height=380)
    with chat_box:
        for msg in st.session_state["messages"]:
            if msg["role"] != "system":
                with st.chat_message(msg["role"]):
                    st.write(msg["content"])

    # Input box stays pinned right underneath the scrollable stream
    user_prompt = st.chat_input("Type a message as a homeowner (e.g., 'I have a leak near my chimney')...")

    if user_prompt:
        # 1. Add user message to our list
        st.session_state["messages"].append({"role": "user", "content": user_prompt})

        # 2. Get AI receptionist reply
        response = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=st.session_state["messages"],
        )
        bot_reply = response.choices[0].message.content
        st.session_state["messages"].append({"role": "assistant", "content": bot_reply})

        # 3. Extract updated lead details into our Python dictionary
        extract_prompt = st.session_state["messages"] + [
            {
                "role": "user",
                "content": (
                    "Extract the customer's name, phone, and issue from the conversation so far. "
                    "Return ONLY valid JSON with keys: name, phone, issue. "
                    "If not mentioned yet, set the value to 'Not provided yet'."
                ),
            }
        ]
        lead_res = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=extract_prompt,
            response_format={"type": "json_object"},
        )
        st.session_state["lead_info"] = json.loads(lead_res.choices[0].message.content)

        # 4. Refresh the page immediately so the new messages appear inside chat_box above!
        st.rerun()

with col2:
    st.markdown("#### 📲 Live Business Owner Alert")
    st.info("This is what gets texted or emailed to the business owner in real time:")
    lead = st.session_state["lead_info"]
    st.write(f"**Customer Name:** {lead.get('name', 'Not provided yet')}")
    st.write(f"**Phone Number:** {lead.get('phone', 'Not provided yet')}")
    st.write(f"**Service Needed:** {lead.get('issue', 'Not provided yet')}")

    if st.button("🔄 Reset Demo Chat"):
        del st.session_state["messages"]
        del st.session_state["lead_info"]
        st.rerun()
    
    if st.button("✉️ Email Chat Recap"):
        summary = summarize_chat(st.session_state["messages"])
        send_recap_email(summary)
        st.success("Sent recap to your company email!")


st.divider()

# 4. Services & Packages Section
st.header("📦 Our Packages")
pkg1, pkg2 = st.columns(2)

with pkg1:
    st.subheader("1. 24/7 AI Lead Capture Agent")
    st.write("- Custom-trained on your exact services, pricing, and hours")
    st.write("- Answers customer questions instantly, day or night")
    st.write("- Captures name, phone number, and job details automatically")
    st.write("- Instant SMS/email alerts sent straight to your team")

with pkg2:
    st.subheader("2. Full Website Overhaul + AI Bundle")
    st.write("- Complete modern, mobile-friendly website redesign")
    st.write("- Built-in 24/7 AI receptionist embedded on every page")
    st.write("- Local Connecticut search visibility (SEO) setup")
    st.write("- Ongoing hosting, updates, and AI maintenance")

st.divider()
st.caption("© 2026 CT AI & Web Solutions | Built in Marlborough, CT")
