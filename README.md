# 🌙 AI Bedtime Story Generator

An intelligent story generation system that creates high-quality, age-appropriate bedtime stories for children (ages 5-10) using **LLM-as-Judge pattern with orchestrated workflow** and iterative quality refinement.

---

## 📋 Original Assignment

### Hippocratic AI Coding Assignment
Welcome to the [Hippocratic AI](https://www.hippocraticai.com) coding assignment

#### Instructions
The attached code is a simple python script skeleton. Your goal is to take any simple bedtime story request and use prompting to tell a story appropriate for ages 5 to 10.
- Incorporate a LLM judge to improve the quality of the story
- Provide a block diagram of the system you create that illustrates the flow of the prompts and the interaction between judge, storyteller, user, and any other components you add
- Do not change the openAI model that is being used.
- Please use your own openAI key, but do not include it in your final submission.
- Otherwise, you may change any code you like or add any files

#### Rules
- This assignment is open-ended
- You may use any resources you like with the following restrictions
   - They must be resources that would be available to you if you worked here (so no other humans, no closed AIs, no unlicensed code, etc.)
   - Allowed resources include but not limited to Stack overflow, random blogs, chatGPT et al
   - You have to be able to explain how the code works, even if chatGPT wrote it
- DO NOT PUSH THE API KEY TO GITHUB. OpenAI will automatically delete it

---

## 🎯 Solution Overview

This implementation delivers a **production-ready** bedtime story generator with the following key features:

### ✨ Key Features

1. **LLM-as-Judge Pattern**: Automated quality evaluation with 4 scoring criteria
2. **Iterative Refinement**: Up to 3 generation attempts with feedback-driven improvements
3. **Story Categorization**: Automatic classification into 5 categories with tailored prompts
4. **Multi-Chapter Stories**: Extended mode for 15-20 minute bedtime stories (2,000-3,000 words)
5. **User Modification Support**: Interactive story editing based on user feedback
6. **Clean Architecture**: Modular design with separation of concerns
7. **Streamlit UI**: User-friendly web interface with story length selector
8. **Comprehensive Logging**: Full observability of the generation workflow
9. **Inappropriate Content Detection**: Blocks unsafe content before generation

### 🏗️ System Architecture

```
User Request → Story Manager → [Generator ⇄ Judge] → Quality Story
                    ↓
            (Iteration Loop: max 3×)
```

**See [ARCHITECTURE.md](ARCHITECTURE.md) for detailed system diagrams and component descriptions.**

---

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- OpenAI API key ([Get one here](https://platform.openai.com/api-keys))

### Installation

1. **Clone or navigate to this directory**

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up your API key**

   Create a `.env` file in the project root:
   ```bash
   cp .env.example .env
   ```

   Edit `.env` and add your OpenAI API key:
   ```
   OPENAI_API_KEY=your_actual_api_key_here
   ```

### Running the Application

#### Option 1: Streamlit Web UI (Recommended)

```bash
streamlit run app.py
```

This will open a web browser with the interactive interface where you can:
- **Choose story length**: Standard (5-8 min) or Extended (15-20 min)
- Enter story requests with helpful examples
- See real-time generation progress
- View detailed evaluation scores
- Request story modifications

#### Option 2: Command Line Interface

```bash
python main.py
```

Simple CLI interface for quick story generation.

---

## 📚 Usage Examples

### Example Story Requests

1. **Adventure Story**:
   ```
   A story about a brave young knight who learns that kindness is stronger than any sword
   ```

2. **Friendship Story**:
   ```
   A tale about a shy rabbit who makes an unlikely friend with a chatty bluebird
   ```

3. **Learning Story**:
   ```
   A bedtime story about a curious girl who discovers why the stars twinkle
   ```

4. **Animal Story**:
   ```
   An adventure of a baby elephant who gets separated from the herd and finds her way home
   ```

5. **Fantasy Story**:
   ```
   A story about a child who finds a magical library where book characters come to life
   ```

### Story Modification Examples

Once a story is generated, you can request modifications:
- "Make it funnier"
- "Add a dragon character"
- "Make the ending happier"
- "Include a lesson about sharing"
- "Make it shorter"

---

## 🧩 System Components

### 1. Story Generator (`story_generator.py`)
- Categorizes story requests (adventure, friendship, learning, animal, fantasy)
- Generates stories using category-specific prompts
- **Multi-chapter generation** for extended stories (4 chapters with continuity)
- Incorporates feedback from judge for regeneration
- Uses GPT-3.5-turbo with optimized prompts

### 2. Story Judge (`story_judge.py`)
- Evaluates stories on 4 criteria (each 1-10):
  - **Age Appropriateness**: Vocabulary and content safety
  - **Narrative Quality**: Structure, plot, characters
  - **Educational Value**: Positive messages and lessons
  - **Engagement Level**: Interest and imagination
- Provides structured feedback for improvements
- Determines pass/fail based on thresholds

### 3. Story Manager (`story_manager.py`)
- Orchestrates the generation workflow
- **Two modes**: Standard (single story) and Extended (multi-chapter)
- Manages iterative refinement loop
- Handles user modification requests
- Detects and blocks inappropriate content
- Returns best story (passed or best attempt)

### 4. Prompt Templates (`prompts.py`)
- System prompts for generator and judge
- Category-specific templates
- Structured evaluation criteria

### 5. Configuration (`config.py`)
- Environment variable management
- Default settings and thresholds
- API configuration

### 6. Streamlit UI (`app.py`)
- User-friendly web interface
- Real-time progress indicators
- Evaluation score dashboard
- Modification request handling

---

## 🎨 Prompt Engineering Strategy

### Generator Prompts
- **Clear Role Definition**: "You are a creative children's storyteller..."
- **Explicit Constraints**: Age range, vocabulary, content safety, length
- **Story Structure**: Beginning, middle, end requirements
- **Category Templates**: Tailored guidance for each story type
- **Feedback Integration**: Previous iteration feedback for improvements

### Judge Prompts
- **Structured Evaluation**: 4 specific criteria with clear definitions
- **JSON Output Format**: Programmatically parseable results
- **Feedback Categories**: Strengths, improvements, specific issues
- **Pass/Fail Threshold**: Overall ≥ 7.0/10, all scores ≥ 6.0/10

### Why This Works
1. **Low Temperature (0.1)**: Consistent, controlled output
2. **Structured Prompts**: Clear expectations and constraints
3. **Iterative Refinement**: Feedback-driven quality improvement
4. **Category Specialization**: Better genre-specific storytelling

---

## 📊 Quality Metrics

### Evaluation Criteria

| Criterion | Weight | Description |
|-----------|--------|-------------|
| Age Appropriateness | 25% | Suitable vocabulary and concepts for 5-10 year olds |
| Narrative Quality | 25% | Clear structure, engaging plot, character development |
| Educational Value | 25% | Positive messages, learning opportunities |
| Engagement Level | 25% | Interesting, relatable, imagination-sparking |

### Quality Thresholds
- **Overall Score**: Must be ≥ 7.0/10
- **Individual Scores**: All must be ≥ 6.0/10
- **Max Iterations**: 3 attempts to reach threshold
- **Fallback**: Returns best attempt if threshold not met

---

## 🔧 Configuration Options

Edit `.env` to customize:

```bash
# API Configuration
OPENAI_API_KEY=your_key_here
OPENAI_MODEL=gpt-3.5-turbo  # DO NOT CHANGE (assignment requirement)

# Generation Settings
MAX_TOKENS=3000              # Maximum story length
TEMPERATURE=0.1              # Creativity level (0.1 = consistent)
MAX_ITERATIONS=3             # Refinement attempts

# Quality Settings
QUALITY_THRESHOLD=7.0        # Minimum overall score
MIN_INDIVIDUAL_SCORE=6.0     # Minimum per-criteria score
```

---

## 🗂️ Project Structure

```
.
├── app.py                  # Streamlit web UI
├── main.py                 # CLI interface (original skeleton)
├── story_manager.py        # Workflow orchestrator
├── story_generator.py      # Story generation logic
├── story_judge.py          # LLM-as-judge evaluation
├── prompts.py              # Prompt templates and categories
├── config.py               # Configuration management
├── requirements.txt        # Python dependencies
├── .env.example            # Environment variable template
├── .env                    # Your API key (DO NOT COMMIT)
├── README.md               # This file
├── ARCHITECTURE.md         # Detailed system architecture
└── IMPLEMENTATION_PLAN.md  # Development approach documentation
```

---

## 🧪 Testing

### Manual Testing

Run the Streamlit app and try various story types:

```bash
streamlit run app.py
```

Test cases to try:
- ✅ Simple character request
- ✅ Complex multi-character story
- ✅ Different story categories
- ✅ Edge cases (very short/long requests)
- ✅ Modification requests

### Observing Quality Control

Watch the console output to see:
- Category detection
- Generation progress
- Evaluation scores per iteration
- Feedback extraction
- Iteration decisions

---

## 🎯 Design Decisions & Rationale

### 1. Multi-Agent Architecture
**Why**: Clear separation between generation and evaluation allows independent optimization and mimics real-world AI systems.

### 2. Bounded Iteration Loop (3 max)
**Why**: Balances quality vs. API cost/latency. Prevents infinite loops. Provides practical constraints.

### 3. Category-Based Templates
**Why**: Improves story relevance and quality. Demonstrates strategic prompt engineering. Minimal additional cost.

### 4. Structured JSON Evaluation
**Why**: Programmatically parseable. Consistent evaluation. Enables automated quality control.

### 5. Low Temperature (0.1)
**Why**: Predictable output. Better structure adherence. Easier to debug. Still creative enough.

---

## 🚨 Known Limitations

1. **API Cost**: Multiple LLM calls per story (categorization + generation + evaluation × iterations)
2. **Latency**: Can take 30-60 seconds for full workflow with iterations
3. **Model Constraint**: Limited to GPT-3.5-turbo (assignment requirement)
4. **No Caching**: Each request is independent (no learning from past stories)
5. **Single Language**: English only

---

## 💡 Future Enhancements

If I had 2 more hours, I would build:

### 1. Story History & Favorites (45 mins)
- Save generated stories to SQLite database
- Allow users to favorite and retrieve previous stories
- Show generation metrics over time

### 2. Character Builder (30 mins)
- Let users create custom characters with attributes
- Maintain character consistency across stories
- Build character library for reuse

### 3. Advanced Caching (20 mins)
- Cache similar requests to reduce API calls
- Semantic similarity matching
- Return cached stories with slight modifications

### 4. A/B Testing Framework (25 mins)
- Generate multiple story variants
- Let users choose best version
- Track preferences to improve prompts
- Build preference model over time

---

## 🤝 Contributing

This is a coding assignment submission. No contributions are expected.

---

## 📝 License

This is a coding assignment submission for Hippocratic AI evaluation purposes.

---

## 📞 Questions?

For questions about this implementation, please refer to:
- **System Architecture**: See [ARCHITECTURE.md](ARCHITECTURE.md)
- **Implementation Strategy**: See [IMPLEMENTATION_PLAN.md](IMPLEMENTATION_PLAN.md)
- **Code**: All files are documented with docstrings and comments

---

**Built with ❤️ for children's bedtime stories | Powered by GPT-3.5-Turbo**