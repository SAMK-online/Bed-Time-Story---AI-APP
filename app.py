"""
Streamlit UI for the Bedtime Story Generator.
"""
import streamlit as st
import os
from story_manager import StoryManager, StoryResult, InappropriateContentError
from config import Config

# Page configuration
st.set_page_config(
    page_title="AI Bedtime Story Generator",
    page_icon="📚",
    layout="wide",
)


def initialize_session_state():
    """Initialize Streamlit session state variables."""
    if "story_result" not in st.session_state:
        st.session_state.story_result = None
    if "api_key_set" not in st.session_state:
        st.session_state.api_key_set = bool(os.getenv("OPENAI_API_KEY"))


def set_api_key(api_key: str):
    """Set the OpenAI API key."""
    os.environ["OPENAI_API_KEY"] = api_key
    Config.OPENAI_API_KEY = api_key
    st.session_state.api_key_set = True


def display_story_result(result: StoryResult):
    """
    Display the generated story with evaluation details.

    Args:
        result: StoryResult object containing story and metadata
    """
    # Display the story
    st.markdown("### 📖 Your Bedtime Story")
    st.markdown("---")

    # Render story with proper markdown formatting
    # This ensures titles (# **Title**) and chapter headers (## **Chapter X**) display correctly
    st.markdown(result.story, unsafe_allow_html=False)

    st.markdown("---")

    # Display metadata
    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Overall Quality", f"{result.evaluation.overall_score:.1f}/10")

    with col2:
        st.metric("Iterations", result.iterations)

    with col3:
        status = "✅ Passed" if result.evaluation.passed else "⚠️ Best Attempt"
        st.metric("Status", status)

    # Show detailed scores in expander
    with st.expander("📊 Detailed Evaluation Scores"):
        scores = result.evaluation.scores

        col1, col2 = st.columns(2)

        with col1:
            st.metric("Age Appropriateness", f"{scores.get('age_appropriate', 0):.1f}/10")
            st.metric("Narrative Quality", f"{scores.get('narrative_quality', 0):.1f}/10")

        with col2:
            st.metric("Educational Value", f"{scores.get('educational_value', 0):.1f}/10")
            st.metric("Engagement Level", f"{scores.get('engagement', 0):.1f}/10")

        # Show feedback
        st.markdown("#### Strengths:")
        for strength in result.evaluation.feedback.get("strengths", []):
            st.markdown(f"- {strength}")

        if result.evaluation.feedback.get("improvements"):
            st.markdown("#### Potential Improvements:")
            for improvement in result.evaluation.feedback.get("improvements", []):
                st.markdown(f"- {improvement}")


def main():
    """Main Streamlit application."""
    initialize_session_state()

    # Header
    st.title("🌙 AI Bedtime Story Generator")
    st.markdown("*Creating magical bedtime stories for children ages 5-10*")

    # Sidebar for configuration
    with st.sidebar:
        st.header("⚙️ Configuration")

        # API Key input (if not set in environment)
        if not st.session_state.api_key_set:
            st.warning("Please enter your OpenAI API key to continue.")
            api_key_input = st.text_input(
                "OpenAI API Key",
                type="password",
                help="Your API key will not be stored permanently",
            )
            if st.button("Set API Key"):
                if api_key_input:
                    set_api_key(api_key_input)
                    st.success("API key set successfully!")
                    st.rerun()
                else:
                    st.error("Please enter a valid API key")
        else:
            st.success("✅ API key configured")

        # System information
        st.markdown("---")
        st.markdown("### 📋 System Info")
        st.markdown(f"**Model:** {Config.OPENAI_MODEL}")
        st.markdown(f"**Max Iterations:** {Config.MAX_ITERATIONS}")
        st.markdown(f"**Quality Threshold:** {Config.QUALITY_THRESHOLD}/10")

        # Instructions
        st.markdown("---")
        st.markdown("### 💡 Tips")
        st.markdown("""
        - Be specific about characters and settings
        - Mention themes you'd like (friendship, bravery, etc.)
        - The system will automatically categorize your request
        - Stories are evaluated for age-appropriateness and quality
        """)

    # Main content area
    if not st.session_state.api_key_set:
        st.info("👈 Please set your OpenAI API key in the sidebar to begin.")
        return

    # Story request input
    st.markdown("### 🎨 What kind of story would you like to hear?")

    # Story length selector
    story_length = st.radio(
        "Story Length:",
        options=["Standard (5-8 minutes)", "Extended (15-20 minutes)"],
        index=0,
        horizontal=True,
        help="Standard: Single story. Extended: Multi-chapter story for longer bedtime reading."
    )

    # Example requests
    examples = [
        "A story about a girl named Alice and her best friend Bob, who happens to be a cat.",
        "An adventure about a brave young knight who learns that kindness is stronger than any sword.",
        "A tale about a curious rabbit who discovers a hidden garden and makes new friends.",
        "A bedtime story about a child who can talk to the stars.",
    ]

    example_choice = st.selectbox(
        "Choose an example or write your own:",
        ["Write my own..."] + examples,
    )

    if example_choice == "Write my own...":
        user_request = st.text_area(
            "Your Story Request:",
            height=100,
            placeholder="Describe the story you'd like to hear...",
        )
    else:
        user_request = st.text_area(
            "Your Story Request:",
            value=example_choice,
            height=100,
        )

    # Generate button
    col1, col2, col3 = st.columns([1, 1, 2])

    with col1:
        generate_button = st.button("✨ Generate Story", type="primary", use_container_width=True)

    with col2:
        if st.session_state.story_result:
            clear_button = st.button("🔄 Clear", use_container_width=True)
            if clear_button:
                st.session_state.story_result = None
                st.rerun()

    # Generate story
    if generate_button:
        if not user_request or not user_request.strip():
            st.error("Please enter a story request.")
        else:
            try:
                # Determine if extended story is requested
                is_extended = "Extended" in story_length

                if is_extended:
                    with st.spinner("📚 Creating your extended multi-chapter story... This will take 2-3 minutes."):
                        # Initialize story manager
                        manager = StoryManager()

                        # Create progress indicators
                        progress_placeholder = st.empty()
                        progress_text = st.empty()

                        progress_placeholder.info("📝 Analyzing your request...")

                        # Show chapter progress
                        progress_text.markdown("**Generating 4-chapter story:**")
                        chapter_status = st.empty()

                        # Generate the long story (this will take longer)
                        import time

                        # Note: We can't directly hook into chapter generation progress,
                        # so we'll generate the story and update afterward
                        result = manager.create_long_story(user_request, num_chapters=4)

                        # Store in session state
                        st.session_state.story_result = result

                        progress_placeholder.success("✅ Extended story generated successfully!")
                        word_count = len(result.story.split())
                        progress_text.success(f"📖 Story complete: {word_count} words (~{word_count//175} minutes reading time)")
                else:
                    with st.spinner("🎭 Creating your magical story... This may take a moment."):
                        # Initialize story manager
                        manager = StoryManager()

                        # Create progress indicators
                        progress_placeholder = st.empty()
                        progress_placeholder.info("📝 Analyzing your request and generating story...")

                        # Generate standard story
                        result = manager.create_story(user_request)

                        # Store in session state
                        st.session_state.story_result = result

                        progress_placeholder.success("✅ Story generated successfully!")

            except InappropriateContentError as e:
                st.error("🚫 Inappropriate Content Detected")
                st.warning(str(e))
                st.info("💡 **Suggested Topics for Bedtime Stories:**\n"
                       "- Adventures with animal friends\n"
                       "- Learning about nature and science\n"
                       "- Making new friends\n"
                       "- Solving puzzles or mysteries\n"
                       "- Magical worlds with positive themes\n"
                       "- Overcoming fears with courage\n"
                       "- Acts of kindness and helping others")
            except ValueError as e:
                st.error(f"Input Error: {str(e)}")
            except Exception as e:
                st.error(f"An error occurred: {str(e)}")
                st.error("Please check your API key and try again.")

    # Display the generated story
    if st.session_state.story_result:
        st.markdown("---")
        display_story_result(st.session_state.story_result)

        # Modification section
        st.markdown("---")
        st.markdown("### 🎨 Want to modify the story?")

        modification_request = st.text_input(
            "What would you like to change?",
            placeholder="e.g., 'Make it funnier', 'Add a dragon', 'Change the ending'...",
        )

        if st.button("🔄 Modify Story"):
            if modification_request:
                try:
                    with st.spinner("🎭 Modifying your story..."):
                        manager = StoryManager()
                        result = st.session_state.story_result

                        modified_result = manager.modify_story(
                            original_story=result.story,
                            modification_request=modification_request,
                            category=result.category,
                        )

                        st.session_state.story_result = modified_result
                        st.success("✅ Story modified successfully!")
                        st.rerun()

                except InappropriateContentError as e:
                    st.error("🚫 Inappropriate Modification Request")
                    st.warning(str(e))
                except Exception as e:
                    st.error(f"Error modifying story: {str(e)}")
            else:
                st.warning("Please enter what you'd like to change about the story.")

    # Footer
    st.markdown("---")
    st.markdown(
        "<div style='text-align: center; color: gray;'>"
        "Made with ❤️ using GPT-3.5-turbo | Age-appropriate stories for children 5-10 years old"
        "</div>",
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()
