import os
import openai

"""
Before submitting the assignment, describe here in a few sentences what you would have built next if you spent 2 more hours on this project:

If I had 2 more hours, I would focus on these enhancements:

1. STORY HISTORY & PERSISTENCE (45 mins)
   - Implement SQLite database to save all generated stories with metadata (scores, category, iterations)
   - Add "favorites" feature for users to bookmark exceptional stories
   - Create a story gallery/library view in the UI
   - Track generation metrics over time (average scores, common categories, iteration patterns)
   - This would enable learning from past successes and provide value to returning users

2. CHARACTER BUILDER & CONSISTENCY (30 mins)
   - Create a character creation form (name, traits, appearance, personality)
   - Store character profiles in database
   - Modify prompts to include character consistency instructions
   - Allow users to select from saved characters for new stories
   - This would enable serialized storytelling and character development across stories

3. SMART CACHING WITH SEMANTIC SIMILARITY (20 mins)
   - Implement embeddings-based similarity matching for story requests
   - Cache generated stories with their request embeddings
   - For similar requests (cosine similarity > 0.85), return cached story with minor variations
   - This would reduce API costs and latency for common story types

4. A/B TESTING FRAMEWORK (25 mins)
   - Generate 2-3 story variants simultaneously (different temperatures or prompt variations)
   - Present variants to user for selection
   - Track which variants users prefer
   - Use preference data to optimize prompt templates over time
   - This would enable continuous improvement through user feedback

These features would transform the system from a stateless story generator into a personalized,
learning platform that improves over time and provides ongoing value to users.
"""

def call_model(prompt: str, max_tokens=3000, temperature=0.1) -> str:
    openai.api_key = os.getenv("OPENAI_API_KEY") # please use your own openai api key here.
    resp = openai.ChatCompletion.create(
        model="gpt-3.5-turbo",
        messages=[{"role": "user", "content": prompt}],
        stream=False,
        max_tokens=max_tokens,
        temperature=temperature,
    )
    return resp.choices[0].message["content"]  # type: ignore

example_requests = "A story about a girl named Alice and her best friend Bob, who happens to be a cat."


def main():
    user_input = input("What kind of story do you want to hear? ")
    response = call_model(user_input)
    print(response)


if __name__ == "__main__":
    main()