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

The system uses this score to decide what the user sees next.

**Formula:**
`Opportunity Score = ((w1 * Readiness) + (w2 * Uncertainty) + (w3 * Weakness)) * Goal_Relevance_Multiplier`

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

*   **w1, w2, w3:** Weights (suggested initial values: 0.4, 0.2, 0.4).
*   **Goal_Relevance_Multiplier:** A value (1.0 to 1.5) derived from the user's onboarding "Why" (e.g., if the user chose "Travel," tags related to "Restaurant" or "Directions" get a higher multiplier).

#### A. Readiness Score (Can they learn it?)
Calculates if the user has the foundation for a concept.
`Readiness = (0.7 * Avg_Prerequisite_Mastery) + (0.3 * Difficulty_Score)`
*   **Go/No-Go Filter:** If any prerequisite tag has a `score` < 0.70, the Readiness for the target tag is forced to **0**.
*   **Difficulty_Score:** Normalized value of `Tag.cefr_level` (A1=1.0, A2=0.8 ... C2=0.2).

#### B. Weakness Score (Are they failing it?)
`Weakness = (0.5 * Instability) + (0.3 * Recency) + (0.2 * Low Confidence)`
*   **Instability:** `UserTagScore.total_lapses / max(1, UserTagScore.opportunity_count)`
*   **Recency:** `(Failures in last 5 reviews) / 5` (calculated from `ReviewLog`).
*   **Low Confidence:** `UserTagScore.hard_grades_on_success / max(1, UserTagScore.total_successes)`

#### C. Uncertainty Score (Is it new?)
`Uncertainty = 1 / (1 + UserTagScore.opportunity_count)`

---

## 3. The Intelligent Loop: Functional Flows

### Flow A: The Profiler (Data Input)
Every time a `ReviewLog` entry is created:

```mermaid
sequenceDiagram
    participant RL as ReviewLog
    participant DB as Database (UserTagScore)
    participant EMA as EMA Calculator
    
    RL->>DB: Look up Note & NoteTags
    loop For Each Tag
        DB->>DB: Increment opportunity_count
        alt Grade is "Again"
            DB->>DB: Increment total_lapses
        else Grade is "Hard"
            DB->>DB: Increment hard_grades_on_success
        end
        DB->>EMA: Update score (EMA)
        DB->>DB: Shift last_five_outcomes
    end
```

### Flow B: SRS Escalation Path (Intervention)
When a user reviews a card, the system checks `Card.lapse_count`:

```mermaid
graph TD
    Start[Card Review] --> Lapses{Lapse Count?}
    Lapses -->|1-2| FSRS[Standard FSRS Adjustment]
    Lapses -->|3| Hack[Fetch & Display LearningHack]
    Lapses -->|4+| CW[Flag as CRITICAL_WEAKNESS]
    CW --> Remediation[Prioritize Remediation Mission]
```

### Flow C: Mission Generator (Action Output)
When the user requests a new "Mission":

```mermaid
flowchart TD
    Request[Request Mission] --> Calc[Calculate Opportunity Score for all Tags]
    Calc --> Select[Select Tag with Highest Score]
    Select --> Prompt[Inject Tag & User Goal into teacher_prompt_template.txt]
    Prompt --> LLM[LLM Generates Roleplay Scenario]
    LLM --> Output[Start Mission]
```

---

## 4. Database Field Reference
The engine is powered by specific fields in the database schema:
*   **Knowledge Graph (Static):** `Tag` (CEFR levels) and `TagRelationship` (Prerequisites).
*   **User State (Dynamic):** `UserTagScore` (Mastery, Lapses, Opportunity counts) and `ReviewLog` (Historical performance).
*   **Intervention Content:** `LearningHack` (Mnemonics and Rules).