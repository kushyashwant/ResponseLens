# Research notes: the treatment pillars this skill borrows

This file explains where each pillar of the skill comes from, so the model using the skill
understands *why* a technique works instead of following it as ritual. Read it when you need
to justify a pillar, extend the skill, or write a treatment plan for someone else's agent.

The analogy is a working metaphor. Schizophrenia is a serious medical condition affecting real
people; LLM failure modes are engineering problems. What transfers is not the illness but the
*treatment logic*: decades of clinical work on how to help a mind that (a) loses track of
information, (b) generates perceptions or beliefs that are not grounded in external reality,
and (c) has trouble noticing either. Those three problems are also the core LLM-agent failures.

## Contents
1. The symptom clusters
2. Evidence-based treatments (what clinicians actually do)
3. How each treatment becomes a pillar
4. Sources

---

## 1. The symptom clusters

Clinicians group schizophrenia symptoms into clusters. Each has a close agent analogue.

| Cluster | Clinical examples | Agent analogue |
|---|---|---|
| **Positive** | Hallucinations (perceiving what isn't there), delusions (fixed beliefs held against evidence) | Hallucinated files, functions, APIs, flags, citations, test results; clinging to a wrong diagnosis of a bug after evidence contradicts it |
| **Disorganized** | Derailment, tangentiality, loose associations | Task drift, scope creep, "while I'm here I also refactored…", answers that wander off the question |
| **Negative** | Avolition (low drive), alogia (poverty of speech) | Stopping early, "you can do the rest", TODO stubs, placeholder code, vague one-line answers |
| **Cognitive** | Working-memory, attention, prospective-memory and executive deficits | Forgetting constraints given earlier, losing details after context compaction, forgetting to come back to a deferred item, poor planning |
| **Insight** | Anosognosia (not recognizing one's own symptoms) | Declaring "done, all tests pass" without running them; high confidence on unverified claims |

Two cognitive *biases* studied heavily in psychosis research are especially relevant:

- **Jumping to conclusions (JTC):** deciding on very little evidence. In the classic "beads task",
  people with delusions request fewer beads before deciding which jar they come from. Agent version:
  acting on the first hypothesis that fits the error message.
- **Bias against disconfirmatory evidence (BADE):** once a belief forms, contrary evidence is
  discounted. Agent version: a fix fails, and the agent tweaks the same fix instead of reconsidering
  the diagnosis.
- **Source-monitoring / reality-monitoring errors:** confusing internally generated content with
  externally perceived content (a key model of hallucinations). Agent version: unable to say whether
  a "fact" came from a file it read, from the user, or from its own guess.

## 2. Evidence-based treatments

Treatment guidelines (US Schizophrenia PORT recommendations; UK NICE CG178; APA practice guideline)
converge on a combination of medication plus psychosocial interventions. The ones that matter here:

### 2.1 Medication and adherence
Antipsychotics reduce positive symptoms, but only if taken consistently; non-adherence is the
single largest driver of relapse. Adherence is supported with *routines and cues* (pill boxes,
fixed times, linking doses to daily anchors), not willpower.

### 2.2 Compensatory Cognitive Training (CCT) — Twamley and colleagues
Teaches people to work *around* cognitive deficits with external aids rather than trying to
fix memory directly. Four domains:
- **Prospective memory:** calendars, to-do lists, a single always-carried notebook, reminders linked to routines.
- **Attention / conversational vigilance:** paraphrase what was said, ask clarifying questions, reduce distractions.
- **Learning and memory:** write it down, chunk it, categorize it, review it.
- **Executive functioning:** a fixed problem-solving procedure (define the problem, brainstorm,
  evaluate, choose, try, assess), self-monitoring, flexible thinking.

Key insight: **external memory beats internal memory** when internal memory is unreliable.

### 2.3 Cognitive Adaptation Training (CAT) — Velligan and colleagues
Changes the *environment* instead of the person: checklists posted where the task happens,
labeled containers, sequenced steps, cues placed at the point of action. Tasks are broken into
small explicit steps so performance does not depend on executive function.

### 2.4 Cognitive Remediation (CR / CRT) — Wykes, Medalia and others
Repeated practice of cognitive skills plus *strategy coaching* and *errorless learning*
(structure the task so errors are prevented rather than made and corrected). Meta-analyses
show moderate gains in cognition and functioning, especially when combined with strategy use.

### 2.5 CBT for psychosis (CBTp)
Treats beliefs as hypotheses to be tested, not facts. Core moves:
- **Reality testing:** "What is the evidence for and against this?" "How could we check?"
- **Generating alternative explanations** for an experience.
- **Behavioral experiments:** run a small test whose result would distinguish explanations.
- Collaborative stance: the therapist and client examine evidence together.

### 2.6 Metacognitive Training (MCT) — Moritz and Woodward
Group program that targets the *biases* behind delusions: jumping to conclusions, belief
inflexibility (BADE), attributional style, overconfidence in false memories, theory-of-mind
errors. Teaches: slow down, gather more data before deciding, consider several explanations,
lower confidence when evidence is thin, and notice when you are more certain than you should be.

### 2.7 Psychoeducation and Illness Management & Recovery (IMR)
Teach the person their own illness: what symptoms look like *for them*, what triggers them, what
early warning signs precede a relapse. Knowledge of one's own failure modes is protective.

### 2.8 Relapse prevention planning
A written plan: personal early warning signs → specific actions → who to contact. Relapse is
usually preceded by recognizable signs (sleep change, withdrawal, odd ideas); acting early
prevents full relapse.

### 2.9 Family intervention and Assertive Community Treatment (ACT)
Involve the support network. ACT teams check in regularly and step in early. The person is not
expected to manage alone; asking for help is part of the treatment, not a failure.

### 2.10 Social skills training
Structured practice in clear communication: state the point, check the listener understood,
ask for clarification rather than guessing.

## 3. From treatment to pillar

| Pillar in SKILL.md | Clinical source | Agent problem it treats |
|---|---|---|
| 1. External Memory (the Chart) | CCT prospective + learning memory; CAT checklists | Forgetting constraints, deferred items, decisions |
| 2. Reality Testing | CBTp evidence-checking; source monitoring | Hallucinated facts, files, APIs, results |
| 3. Slow Thinking | MCT (JTC, BADE, overconfidence) | Acting on first hypothesis; clinging to a failed one |
| 4. Structured Routine | CAT; CCT executive 6-step problem solving; errorless learning | Drift, disorganization, perseveration loops |
| 5. Grounding Doses | Medication adherence via routines | Gradual drift from the request over long tasks / after compaction |
| 6. Insight Check (Discharge Exam) | Psychoeducation; anosognosia research | Claiming done without verification |
| 7. Relapse Prevention & Support | Relapse plans; family / ACT involvement | Escalating spirals, silent guessing instead of asking |

## 4. Sources (for further reading)

- Twamley EW, Vella L, Burton CZ, Heaton RK, Jeste DV (2012). Compensatory cognitive training for
  psychosis: effects in a randomized controlled trial. *Journal of Clinical Psychiatry*.
- Velligan DI et al. Cognitive Adaptation Training studies (e.g., *American Journal of Psychiatry*, 2000;
  *Schizophrenia Bulletin*, 2008).
- Wykes T, Huddy V, Cellard C, McGurk SR, Czobor P (2011). A meta-analysis of cognitive remediation
  for schizophrenia. *American Journal of Psychiatry*.
- Moritz S, Woodward TS (2007). Metacognitive training in schizophrenia: from basic research to
  knowledge translation and intervention. *Current Opinion in Psychiatry*.
- Garety PA, Freeman D et al. on jumping-to-conclusions and reasoning biases in delusions.
- Johnson MK, Hashtroudi S, Lindsay DS (1993). Source monitoring. *Psychological Bulletin*.
- Mueser KT et al. Illness Management and Recovery program.
- Dixon LB et al. (2010). The 2009 Schizophrenia PORT psychosocial treatment recommendations.
  *Schizophrenia Bulletin*.
- NICE (2014). Psychosis and schizophrenia in adults: prevention and management (CG178).
