# System Architecture - AI Bedtime Story Generator

## System Overview

This system implements an **orchestrated multi-component architecture using LLM-as-Judge pattern** with iterative refinement to generate high-quality bedtime stories for children aged 5-10 years old.

## High-Level Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│                         USER INTERFACE                               │
│                    (Streamlit Web Application)                       │
│  - Story request input                                               │
│  - Story display with evaluation scores                              │
└────────────────────────────┬────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                      STORY MANAGER                                   │
│                    (Workflow Orchestrator)                           │
│                                                                       │
│  • Coordinates component interactions                                │
│  • Manages iteration loop (up to 3 attempts)                        │
│  • Returns best story (passed or best attempt)                       │
└─┬──────────────────┬──────────────────┬─────────────────────────────┘
  │                  │                  │
  │                  │                  │
  ▼                  ▼                  ▼
┌─────────────┐  ┌──────────────┐  ┌──────────────┐
│  Request    │  │    Story     │  │    Story     │
│  Analyzer   │  │  Generator   │  │    Judge     │
│             │  │ (Storyteller)│  │  (LLM-as-    │
│             │  │              │  │   Judge)     │
└─────┬───────┘  └──────┬───────┘  └──────┬───────┘
      │                 │                  │
      │                 │                  │
      ▼                 ▼                  ▼
┌──────────────────────────────────────────────────┐
│            OpenAI API (GPT-3.5-Turbo)            │
│         • Categorization prompts                 │
│         • Story generation prompts               │
│         • Story evaluation prompts               │
└──────────────────────────────────────────────────┘
```

## Prompt Flow Diagram

### Primary Story Generation Flow (Illustrates Prompt Flow and Component Interactions)

```
START
  │
  ▼
User enters story request
  │
  ▼
[Story Manager] Validate input
  │
  ├─ Empty/Invalid ──→ Return Error
  │
  ▼
[Story Generator] Categorize request
  │
  │ Prompt: Categorization prompt sent to LLM
  │
  ▼
SELECT category-specific template
  │
  ▼
┌─────────────────────────────────────────┐
│     ITERATION LOOP (max 3 times)        │
│                                         │
│  ┌────────────────────────────────┐    │
│  │ [Story Generator] Generate Story│    │
│  │                                 │    │
│  │ Prompt sent to LLM:             │    │
│  │  • System prompt (role, age)    │    │
│  │  • Category-specific template   │    │
│  │  • User request                 │    │
│  │  • Feedback (if iter > 1)       │    │
│  │                                 │    │
│  │ LLM Response: Generated story   │    │
│  └─────────────┬──────────────────┘    │
│                ▼                        │
│  ┌────────────────────────────────┐    │
│  │ [Story Judge] Evaluate Story   │    │
│  │                                 │    │
│  │ Prompt sent to LLM:             │    │
│  │  • Evaluation criteria          │    │
│  │  • Story text to evaluate       │    │
│  │  • JSON format requirements     │    │
│  │                                 │    │
│  │ LLM Response:                   │    │
│  │  • Scores (1-10 for each)       │    │
│  │  • Feedback (strengths/issues)  │    │
│  │  • Pass/fail decision           │    │
│  └─────────────┬──────────────────┘    │
│                ▼                        │
│         Decision Point:                 │
│         Overall ≥ 7.0 AND               │
│         All scores ≥ 6.0?              │
│                │                        │
│        ┌───────┴───────┐               │
│        ▼               ▼               │
│       YES              NO               │
│        │               │               │
│        │               ▼               │
│        │    Extract feedback from Judge│
│        │    (Improvements & issues)     │
│        │               │               │
│        │               ▼               │
│        │    More iterations left?       │
│        │         │                      │
│        │    ┌────┴────┐                │
│        │    ▼         ▼                │
│        │   YES       NO                 │
│        │    │         │                │
│        │    └──Loop───┘                │
│        │      (Feedback passed back    │
│        │       to Generator in next    │
│        │       iteration prompt)       │
│        │              │                │
│        └──────┬───────┘                │
│               ▼                         │
└───────────────────────────────────────┘
                │
                ▼
Return StoryResult to User:
  - Final story text
  - Evaluation scores
  - Iterations count
                │
                ▼
[User Interface] Display story with scores
                │
                ▼
              END
```

## Component Interaction Summary

### Prompt Flow Between Components:

1. **User → Story Manager**: Story request
2. **Story Manager → Story Generator**: Request categorization
   - **Prompt sent to LLM**: Categorization prompt
3. **Story Manager → Story Generator**: Generate story
   - **Prompt sent to LLM**: System prompt + category template + user request + feedback (if iterating)
4. **Story Manager → Story Judge**: Evaluate story
   - **Prompt sent to LLM**: Evaluation criteria + story text + JSON format requirements
5. **Story Judge → Story Manager**: Evaluation results
   - **Contains**: Scores, feedback, pass/fail decision
6. **Story Manager → Story Generator** (if not passed): Regenerate with feedback
   - **Feedback included in next generation prompt**
7. **Story Manager → User**: Final story with evaluation scores

### Key Interactions:

- **Story Generator (Storyteller)** and **Story Judge** interact through the **Story Manager**
- **Story Manager** orchestrates the flow and manages the iteration loop
- **Feedback flows from Judge → Manager → Generator** for iterative improvement
- All components communicate with **OpenAI API (GPT-3.5-Turbo)** via prompts
- **User** interacts with the system through the **User Interface**

---

**Model**: GPT-3.5-Turbo (unchanged, as required by assignment)
