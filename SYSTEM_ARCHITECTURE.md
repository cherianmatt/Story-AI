

## Block Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                          USER INTERFACE                          │
│                  (Story Request Input)                           │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         │ user_request
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                  MAIN ORCHESTRATOR                              │
│          (generate_story_with_judging)                          │
│  - Manages iteration loop                                       │
│  - Tracks refinement attempts (max 3)                           │
│  - Decides when to output or refine                            │
└──────────────────────┬──────────────────────────────────────────┘
                       │
        ┌──────────────┴──────────────┐
        │                             │
        ▼                             ▼
   ┌─────────────────┐         ┌──────────────────┐
   │  STORYTELLER    │         │   QUALITY JUDGE  │
   │   (LLM v0.28)   │         │   (LLM v0.28)    │
   │                 │         │                  │
   │ - Generates     │         │ - Evaluates on 6 │
   │   age-appropriate          │   criteria:      │
   │   bedtime story │         │   • Age-appropriate
   │ - Takes feedback│         │   • Engagement   │
   │   for refinement│         │   • Bedtime tone │
   │ - Temperature: 0.7│       │   • Length       │
   │                 │         │   • Moral/Lesson │
   │                 │         │   • Fulfillment  │
   └────────┬────────┘         │                  │
            │                  │ - Scores: 1-10  │
            │                  │ - Provides      │
            │                  │   feedback      │
            │                  │ - Temperature: 0.1
            │                  └────────┬─────────┘
            │                           │
            │        quality_score      │
            │        feedback <─────────┘
            │                           
            │                           
        ┌───┴─────────────────────────┐
        │                             │
        ▼                             ▼
    ┌─────────────┐            ┌──────────────┐
    │ Score ≥ 7?  │            │ Refinement   │
    └──┬────┬─────┘            │ Feedback     │
       │    │                  │              │
   YES│    │NO                 └──────┬───────┘
      │    └────────────┬──────────────┘
      │                 │ feedback
      │                 ▼
      │            ┌──────────────┐
      │            │  ITERATION   │
      │            │  CHECK       │
      │            │              │
      │            │ iterations  │
      │            │ < 3?        │
      │            └──┬───────┬──┘
      │               │       │
      │          YES  │       │ NO
      │            ┌──┘       └──┐
      │            │             │
      │            ▼             ▼
      │      ┌──────────┐   ┌──────────────┐
      │      │ REFINE   │   │ OUTPUT FINAL │
      │      │ STORY    │   │ STORY        │
      │      └──┬───────┘   └──────┬───────┘
      │         │                  │
      └─────────┴──────────────────┘
                 │
                 ▼
        ┌────────────────────┐
        │   OUTPUT DISPLAY   │
        │   (Final Story)    │
        └────────────────────┘
```




