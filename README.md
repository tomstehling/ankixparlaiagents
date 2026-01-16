# AnkixParlai Agents

This directory contains the Intelligent Orchestrator Engine for AnkixParlai, a closed-loop adaptive learning system.

## 1. System Overview

The Orchestrator AI functions as an adaptive loop that continuously profiles the user's knowledge, evaluates learning priorities, and triggers targeted interventions.

```mermaid
graph TD
    A[User Interaction] -->|SRS Reviews / Chat| B(Profiling)
    B -->|Update User Knowledge Graph| C{Evaluating}
    C -->|Calculate Opportunity Score| D(Acting)
    D -->|Select Mission / Intervention| A
```

1.  **Profiling:** Converting user interactions into a digital twin of the user’s knowledge (the **User Knowledge Graph**).
2.  **Evaluating:** Calculating an **Opportunity Score** for every concept in the syllabus.
3.  **Acting:** Selecting the optimal next "Mission" or "Intervention" based on that score.

---

## 2. The Core Algorithms

### 2.1. The Opportunity Score (Priority Ranking)

The system uses this score to decide what the user sees next. It balances what the user is ready for, what they are struggling with, and what is new.

```mermaid
graph LR
    Readiness --> OS[Opportunity Score]
    Uncertainty --> OS
    Weakness --> OS
    Goal[Goal Relevance Multiplier] --> OS
    
    subgraph Components
    Readiness
    Uncertainty
    Weakness
    end
```

*   **Readiness:** Weighted combination of prerequisite mastery and concept difficulty.
*   **Weakness:** Based on performance instability, recent failures, and low confidence levels.
*   **Uncertainty:** Prioritizes new concepts or those with fewer interactions.
*   **Goal Relevance:** A multiplier derived from the user's stated goals (e.g., Travel, Business) to prioritize relevant vocabulary and grammar.

#### A. Readiness (Can they learn it?)
Calculates if the user has the foundation for a concept.
*   **Prerequisite Filter:** If foundation concepts aren't mastered, the readiness for advanced concepts is capped.
*   **Difficulty Scaling:** Adjusts based on the CEFR level of the tag.

#### B. Weakness (Are they failing it?)
Identifies concepts where the user is struggling.
*   **Instability:** Frequent lapses relative to total exposure.
*   **Recency:** Performance trends in the most recent reviews.
*   **Low Confidence:** High frequency of "Hard" grades even on successful reviews.

---

## 3. The Intelligent Loop: Functional Flows

### Flow A: The Profiler (Data Input)
Every time a user interacts with the system, the Profiler updates the User Knowledge Graph by analyzing performance metrics and updating Mastery scores using an exponential moving average.

```mermaid
sequenceDiagram
    participant RL as Interaction Log
    participant DB as User Knowledge Graph
    participant EMA as Analytics Engine
    
    RL->>DB: Identify associated Tags
    loop For Each Tag
        DB->>DB: Update interaction counts
        DB->>DB: Record success/failure metrics
        DB->>EMA: Calculate new Mastery score
        DB->>DB: Update performance history
    end
```

### Flow B: SRS Escalation Path (Intervention)
The system monitors lapses for specific cards to trigger progressively stronger pedagogical interventions.

```mermaid
graph TD
    Start[Card Review] --> Lapses{Lapse Intensity?}
    Lapses -->|Low| FSRS[Standard SRS Adjustment]
    Lapses -->|Medium| Hack[Display Pedagogical Mnemonics/Rules]
    Lapses -->|High| CW[Flag as Critical Weakness]
    CW --> Remediation[Prioritize Targeted Remediation Mission]
```

### Flow C: Mission Generator (Action Output)
When a user starts a new "Mission," the generator selects the most relevant concept based on the highest Opportunity Score and creates a personalized learning scenario.

```mermaid
flowchart TD
    Request[Request Mission] --> Calc[Rank all Tags by Opportunity Score]
    Calc --> Select[Select Top Priority Tag]
    Select --> Prompt[Contextualize Tag with User Goals]
    Prompt --> LLM[Generate Interactive Roleplay]
    LLM --> Output[Start Learning Session]
```

---

## 4. Data Architecture Reference
The engine is powered by:
*   **Knowledge Graph (Static):** Taxonomy of tags, CEFR levels, and prerequisite relationships.
*   **User State (Dynamic):** Personalized mastery levels, lapse counts, and interaction history.
*   **Intervention Content:** Specialized learning hacks, rules, and mnemonics.
