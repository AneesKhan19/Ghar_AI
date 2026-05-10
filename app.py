import streamlit as st
import tempfile
import os
from dotenv import load_dotenv

load_dotenv()


from manager_agent import run_manager
from suggestion_agent import run_suggestion_agent

st.set_page_config(page_title="GharAI", page_icon="🏠", layout="wide")

st.title("GharAI — Intelligent Interior Design Assistant")
st.subheader("Powered by Multi-Agent AI")

# --- SIDEBAR ---
with st.sidebar:
    st.header("Project Settings")
    currency = st.selectbox("Currency", ["PKR", "USD", "EURO", "GBP"])
    style_preference = st.selectbox(
        "Style Preference", 
        ["Modern", "Traditional", "Contemporary", "Minimalist"]
    )
    budget = st.number_input(f"Total Budget ({currency})", min_value=0.0, value=50000.0, step=1000.0)
    
    st.markdown("---")
    st.info("Make sure your `OPENAI_API_KEY` is exported in your environment or set in the agent files!")

# Helper function to temporarily save the uploaded image for GPT-4o vision
def save_uploaded_file(uploaded_file):
    if uploaded_file is not None:
        temp_dir = tempfile.gettempdir()
        file_path = os.path.join(temp_dir, uploaded_file.name)
        with open(file_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        return file_path
    return None

# --- MAIN AREA ---
tab1, tab2 = st.tabs(["Calculate by Rooms", "Analyze Room Image Only"])

# TAB 1: Calculate by Rooms
with tab1:
    st.header("Room Details")
    room_mode = st.radio("Mode", ["Single Room", "Multiple Rooms"], horizontal=True)
    
    rooms_data = []
    
    if room_mode == "Single Room":
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            r_name = st.text_input("Room Name", value="Living Room", key="s_name")
        with col2:
            r_len = st.number_input("Length (ft)", min_value=1.0, value=15.0, step=0.5, key="s_len")
        with col3:
            r_wid = st.number_input("Width (ft)", min_value=1.0, value=12.0, step=0.5, key="s_wid")
        with col4:
            r_hgt = st.number_input("Height (ft)", min_value=1.0, value=10.0, step=0.5, key="s_hgt")
        
        rooms_data.append({
            "room_name": r_name, 
            "length": r_len, 
            "width": r_wid, 
            "height": r_hgt
        })
        
    else:
        # Multiple Rooms State Management
        if 'room_count' not in st.session_state:
            st.session_state.room_count = 1
            
        for i in range(st.session_state.room_count):
            st.markdown(f"**Room {i+1}**")
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                r_name = st.text_input(f"Name", value=f"Room {i+1}", key=f"m_name_{i}")
            with col2:
                r_len = st.number_input(f"Length (ft)", min_value=1.0, value=15.0, step=0.5, key=f"m_len_{i}")
            with col3:
                r_wid = st.number_input(f"Width (ft)", min_value=1.0, value=12.0, step=0.5, key=f"m_wid_{i}")
            with col4:
                r_hgt = st.number_input(f"Height (ft)", min_value=1.0, value=10.0, step=0.5, key=f"m_hgt_{i}")
            rooms_data.append({
                "room_name": r_name, 
                "length": r_len, 
                "width": r_wid, 
                "height": r_hgt
            })
            
        if st.button("➕ Add Another Room"):
            st.session_state.room_count += 1
            st.rerun()
            
    st.markdown("---")
    uploaded_image_tab1 = st.file_uploader("Upload Room Photo (Optional)", type=["jpg", "jpeg", "png"], key="upload_t1")
    
    if st.button("🚀 Generate Full Plan", type="primary"):
        image_path = save_uploaded_file(uploaded_image_tab1)
        
        with st.spinner("GharAI Manager is orchestrating agents and generating your report..."):
            try:
                final_report = run_manager(
                    rooms_data=rooms_data,
                    budget=budget,
                    currency=currency,
                    style_preference=style_preference,
                    image_path=image_path
                )
                st.success("Plan Generated Successfully!")
                st.markdown(final_report)
            except Exception as e:
                st.error(f"Error communicating with OpenAI API: {str(e)}")

# TAB 2: Analyze Room Image Only
with tab2:
    st.header("Analyze Room Image Only")
    uploaded_image_tab2 = st.file_uploader("Upload Room Photo", type=["jpg", "jpeg", "png"], key="upload_t2")
    user_brief = st.text_area("Briefly describe what you want to achieve:", placeholder="E.g., I want to make it look bigger and brighter.")
    
    if st.button("🔍 Analyze Image", type="primary"):
        if not uploaded_image_tab2:
            st.warning("⚠️ Please upload an image to proceed.")
        else:
            image_path = save_uploaded_file(uploaded_image_tab2)
            
            with st.spinner("Suggestion Agent is analyzing your image..."):
                try:
                    # Combine sidebar style preference with user's specific brief
                    combined_style = f"Style Preference: {style_preference}. User Brief: {user_brief}"
                    
                    suggestions = run_suggestion_agent(
                        rooms_data=[], # Empty for this tab
                        total_cost=0,  # Empty for this tab
                        budget=budget, 
                        currency=currency, 
                        style_preference=combined_style, 
                        image_path=image_path
                    )
                    st.success("Analysis Complete!")
                    st.markdown(suggestions)
                except Exception as e:
                    st.error(f"Error communicating with OpenAI API: {str(e)}")

# --- CHAT INTERFACE ---
st.markdown("---")
st.header("Chat with GharAI")

from calculator_agent import run_calculator_agent
from openai import OpenAI

if "messages" not in st.session_state:
    st.session_state.messages = []

# display chat history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

user_input = st.chat_input("Ask GharAI anything...")
if user_input:
    # Add user message
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)
    
    with st.chat_message("assistant"):
        with st.spinner("Analyzing and routing your request..."):
            try:
                client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
                
                # Intelligent router logic
                router_prompt = (
                    "Analyze the user's message and determine the intent. Return ONLY ONE of the following keywords:\n"
                    "- CALCULATE (if they ask for costs, estimates, calculations, dimensions, or quantities)\n"
                    "- SUGGEST (if they ask for design ideas, colors, materials, tips, or aesthetics)\n"
                    "- GENERAL (if they ask for a full plan, both costs and suggestions, or if the intent is ambiguous)"
                )
                
                route_res = client.chat.completions.create(
                    model="gpt-4o",
                    messages=[
                        {"role": "system", "content": router_prompt},
                        {"role": "user", "content": user_input}
                    ],
                    temperature=0
                )
                route = route_res.choices[0].message.content.strip().upper()
                
                # Extract dimensions
                extract_prompt = (
                    "Extract room dimensions from the user's message. If no dimensions are given, return '12,12,9'. "
                    "Return exactly as 'length,width,height' in numbers."
                )
                ext_res = client.chat.completions.create(
                    model="gpt-4o",
                    messages=[
                        {"role": "system", "content": extract_prompt},
                        {"role": "user", "content": user_input}
                    ],
                    temperature=0
                )
                try:
                    l, w, h = map(float, ext_res.choices[0].message.content.split(","))
                except:
                    l, w, h = 12.0, 12.0, 9.0
                    
                chat_rooms_data = [{"room_name": "Chat Room", "length": l, "width": w, "height": h}]
                
                # Handle image if uploaded in any tab and user might be referencing it
                chat_image_path = None
                if 'uploaded_image_tab1' in locals() and uploaded_image_tab1:
                    chat_image_path = save_uploaded_file(uploaded_image_tab1)
                elif 'uploaded_image_tab2' in locals() and uploaded_image_tab2:
                    chat_image_path = save_uploaded_file(uploaded_image_tab2)
                    
                # Route the request
                if "CALCULATE" in route:
                    st.toast("Routing to Calculator Agent...")
                    response_text, _ = run_calculator_agent(chat_rooms_data, budget, currency, chat_image_path)
                elif "SUGGEST" in route:
                    st.toast("Routing to Suggestion Agent...")
                    combined_style = f"Style Preference: {style_preference}. User Message: {user_input}"
                    response_text = run_suggestion_agent(chat_rooms_data, 0, budget, currency, combined_style, chat_image_path)
                else:
                    st.toast("Routing to Manager Agent...")
                    response_text = run_manager(chat_rooms_data, budget, currency, style_preference, chat_image_path)
                    
                st.markdown(response_text)
                st.session_state.messages.append({"role": "assistant", "content": response_text})
            except Exception as e:
                st.error(f"Chat error: {str(e)}")
