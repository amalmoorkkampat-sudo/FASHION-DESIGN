import streamlit as st
import openai
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# Initialize OpenAI client
if OPENAI_API_KEY:
    client = openai.OpenAI(api_key=OPENAI_API_KEY)
else:
    st.error("OpenAI API key not found. Please set it in your .env file.")
    st.stop() # Stop the app if API key is missing

# --- Helper Functions ---

def get_chat_response(messages):
    """Gets a chat response from OpenAI's GPT-4."""
    try:
        response = client.chat.completions.create(
            model="gpt-4",
            messages=messages,
            temperature=0.7, # Adjust for creativity
            max_tokens=300
        )
        return response.choices[0].message.content
    except Exception as e:
        st.error(f"Error getting chat response: {e}")
        return "I'm having trouble connecting right now. Please try again later."

def generate_fashion_image(prompt_description):
    """Generates an image using DALL-E 3 based on a text prompt."""
    try:
        st.info("Generating your fashion design sketch... this might take a moment!")
        response = client.images.generate(
            model="dall-e-3",
            prompt=f"Fashion design sketch: {prompt_description}. Style is professional, detailed, artistic, high-fashion.",
            size="1024x1024",
            quality="standard",
            n=1,
        )
        image_url = response.data[0].url
        return image_url
    except Exception as e:
        st.error(f"Error generating image: {e}")
        return None

def get_color_palette(mood_or_season):
    """Suggests a color palette based on mood or season."""
    mood_or_season = mood_or_season.lower()
    palettes = {
        "spring": "Soft pastels: mint green, baby blue, blush pink, lavender, daffodil yellow.",
        "summer": "Bright and vibrant: coral, turquoise, fuchsia, sunny yellow, royal blue.",
        "autumn": "Earthy tones: deep orange, forest green, burgundy, mustard yellow, chocolate brown.",
        "winter": "Cool and rich: icy blue, emerald green, deep purple, silver, classic black and white.",
        "calm": "Neutrals and muted tones: beige, light grey, dusty rose, sage green, off-white.",
        "bold": "High contrast: electric blue, fiery red, jet black, stark white, neon green.",
        "elegant": "Classic sophisticated: charcoal grey, navy blue, cream, gold accents, deep plum.",
        "playful": "Bright and diverse: sky blue, lemon yellow, candy pink, lime green, orange."
    }
    return palettes.get(mood_or_season, "I can suggest palettes for seasons (spring, summer, autumn, winter) or moods (calm, bold, elegant, playful).")

# --- Streamlit App ---

st.set_page_config(page_title="Fashion Design Chatbot", layout="wide")

st.title("👗 Fashion Design Chatbot 🎨")
st.markdown("""
Welcome to your personal AI fashion assistant! I can:
- *Chat* about fashion trends, styling advice, and design concepts.
- *Generate sketches* of your design ideas.
- Suggest *color palettes* for different moods or seasons.
""")

# Initialize chat history in session state
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "system", "content": "You are a highly skilled and creative fashion designer and personal stylist. Provide insightful advice, innovative design ideas, and always maintain a professional yet approachable tone. Focus on sustainability, current trends, and classic elegance. When a user asks to 'design' or 'sketch' something, use the image generation tool. When they ask for 'colors' or 'palette' suggest colors."}
    ]

# Display chat messages
for message in st.session_state.messages:
    if message["role"] != "system":
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

# User input
if prompt := st.chat_input("Ask me about fashion, design, or generate a sketch!"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Check for specific commands first
    if "generate sketch" in prompt.lower() or "design a" in prompt.lower() or "draw a" in prompt.lower():
        with st.chat_message("assistant"):
            sketch_description = prompt.replace("generate sketch of", "").replace("design a", "").replace("draw a", "").strip()
            if sketch_description:
                image_url = generate_fashion_image(sketch_description)
                if image_url:
                    st.image(image_url, caption=f"Your design sketch for: {sketch_description}")
                    st.markdown(f"[View Full Size Image]({image_url})")
                    st.session_state.messages.append({"role": "assistant", "content": f"Here is a sketch for '{sketch_description}'. I hope it captures your vision!"})
                else:
                    st.write("I couldn't generate the image right now. Please try again or refine your description.")
                    st.session_state.messages.append({"role": "assistant", "content": "I couldn't generate the image right now. Please try again or refine your description."})
            else:
                st.write("Please provide a description for the sketch you'd like me to generate.")
                st.session_state.messages.append({"role": "assistant", "content": "Please provide a description for the sketch you'd like me to generate."})

    elif "color palette for" in prompt.lower() or "colors for" in prompt.lower():
        with st.chat_message("assistant"):
            mood_or_season = prompt.lower().split("color palette for")[-1].split("colors for")[-1].strip().replace("?", "").replace("the", "").strip()
            if mood_or_season:
                palette = get_color_palette(mood_or_season)
                st.write(f"For a *{mood_or_season}* aesthetic, consider these colors: {palette}")
                st.session_state.messages.append({"role": "assistant", "content": f"For a *{mood_or_season}* aesthetic, consider these colors: {palette}"})
            else:
                st.write("Please tell me a mood or season for the color palette, e.g., 'color palette for summer'.")
                st.session_state.messages.append({"role": "assistant", "content": "Please tell me a mood or season for the color palette, e.g., 'color palette for summer'."})

    else:
        # Regular chat response
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                full_response = ""
                # Use a temporary list of messages for the API call to avoid modifying session state until response is ready
                temp_messages = [{"role": m["role"], "content": m["content"]} for m in st.session_state.messages]
                
                # Get the last two user messages and previous assistant response to give GPT more context
                # temp_messages = st.session_state.messages[-4:] if len(st.session_state.messages) > 4 else st.session_state.messages
                
                assistant_response = get_chat_response(temp_messages)
                if assistant_response:
                    st.markdown(assistant_response)
                    st.session_state.messages.append({"role": "assistant", "content": assistant_response})
                else:
                    st.write("I couldn't get a response right now.")
                    st.session_state.messages.append({"role": "assistant", "content": "I couldn't get a response right now."})
