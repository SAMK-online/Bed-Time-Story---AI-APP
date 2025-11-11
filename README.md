# 🌙 AI Bedtime Story Generator

High-quality, age-appropriate bedtime stories (ages 5-10) using **LLM-as-Judge** pattern with multi-agent architecture.

## ✨ Key Features

- **LLM-as-Judge**: Automated quality evaluation (4 criteria, iterative refinement)
- **Multi-Chapter Stories**: Standard (5-8 min) or Extended (15-20 min) modes
- **Story Categorization**: Auto-classifies into 5 categories with tailored prompts
- **Content Safety**: Detects and blocks inappropriate content
- **Interactive UI**: Streamlit interface with real-time progress & modification support

## 🚀 Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Configure API key
cp .env.example .env
# Edit .env: OPENAI_API_KEY=your_key_here

# Run
streamlit run app.py
```

## 📖 How It Works

```
User Request → Categorize → Generate → Judge → [Pass? Return : Refine] → Story
                                          ↑______________|
                                       (max 3 iterations)
```

1. System categorizes request (adventure/friendship/learning/animal/fantasy)
2. Generator creates story using category-specific prompts
3. Judge evaluates on 4 criteria (age-appropriate, narrative, educational, engagement)
4. If score < 7.0/10, regenerate with feedback (max 3 attempts)
5. Return story with evaluation scores

## 🏗️ Architecture

```
┌─────────────┐
│     UI      │ (Streamlit)
└──────┬──────┘
       │
┌──────▼──────┐
│   Manager   │ (Orchestration)
└──┬────────┬─┘
   │        │
┌──▼───┐ ┌─▼────┐
│ Gen  │ │Judge │ (Multi-agent loop)
└──────┘ └──────┘
   │________│
        │
   ┌────▼────┐
   │GPT-3.5  │
   └─────────┘
```

**Core Files:**
- `story_manager.py` - Orchestration & workflow
- `story_generator.py` - Story creation with multi-chapter support
- `story_judge.py` - LLM-as-judge evaluation
- `prompts.py` - Prompt engineering templates
- `app.py` - Streamlit UI

**Full diagrams:** [ARCHITECTURE.md](ARCHITECTURE.md)

## 📊 Evaluation

**Criteria (1-10 scale):**
- Age Appropriateness - Vocabulary & safety
- Narrative Quality - Structure & plot
- Educational Value - Lessons & values
- Engagement - Interest & imagination

**Pass Threshold:** Overall ≥ 7.0, all scores ≥ 6.0

## 🧪 Testing

```bash
python test_system.py                    # Standard stories
python test_multi_chapter.py             # Extended stories
python test_inappropriate_content.py     # Safety checks
```

## 📋 Assignment Requirements

✅ **LLM Judge** - 4-criteria evaluation with iterative refinement
✅ **Block Diagram** - [ARCHITECTURE.md](ARCHITECTURE.md)
✅ **Age Appropriate** - Stories for 5-10 year olds
✅ **Model** - gpt-3.5-turbo (unchanged per requirements)
✅ **API Key** - Secured in .env (gitignored)

**Suggested enhancements:**
- ✅ Story arcs & categorization
- ✅ User feedback & modifications
- ✅ Tailored generation per category

## 🎯 Key Design Decisions

1. **Multi-Agent Pattern** - Separate generator/judge for modularity
2. **Iterative Refinement** - Max 3 attempts prevents infinite loops
3. **Category Templates** - Improves genre-specific storytelling
4. **Multi-Chapter Mode** - Workaround for GPT-3.5-turbo length limits (generates 4 connected chapters)
5. **Safety Layer** - Detects refusal patterns before evaluation

## 💡 Future Work (2+ hours)

See [main.py](main.py) lines 5-37 for detailed enhancements:
- Story history & favorites
- Character builder & consistency
- Smart caching with embeddings
- A/B testing framework

---

**Detailed Docs:** [ARCHITECTURE.md](ARCHITECTURE.md) | [MULTI_CHAPTER_IMPLEMENTATION.md](MULTI_CHAPTER_IMPLEMENTATION.md) | [IMPLEMENTATION_PLAN.md](IMPLEMENTATION_PLAN.md)
