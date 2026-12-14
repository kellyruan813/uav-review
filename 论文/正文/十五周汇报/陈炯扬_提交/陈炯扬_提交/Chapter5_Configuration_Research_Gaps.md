# Chapter 5 — configuration and mechanism research gaps

Scope: the configuration/mechanism side of Chapter 5. The control-side gaps are in `AM-022R1F_提交/Chapter5_Control_Research_Gaps.md`. This note is intended to be merged into the shared Chapter 5; it is not a standalone chapter.

## G1. The task–mechanism design map is qualitative, not predictive

**Evidence.** Figure 3-1a places the six tasks in the interaction-mode × continuity plane, but the positions are synthesized from reported systems, not from a quantitative design model. Table 3-1 and Table 3-2 give ranges for spraying, seeding, fertilization, pruning, and pollination, but the ranges come from different crops, machines, and test protocols. No reviewed study reports a task-to-mechanism selection rule that predicts performance for a new crop.

**Why it matters.** Without a design map, a new crop or orchard architecture forces a new prototype instead of a guided selection. The review can describe what exists, but cannot answer “which mechanism should be used for this task” with evidence.

**Possible direction.** Build a normalized task–mechanism database with three mandatory fields: interaction mode, task target (area/individual), and performance denominator (attempts, reachable targets, or area). Use it to test whether mode and target specificity predict success/cycle time better than crop name.

**Link to Chapter 3.** Section 3.5; Figure 3-1a; Tables 3-1—3-3.

## G2. Non-contact mechanisms are actuator-closed but agronomically open

**Evidence.** Spraying flow can be closed by a flowmeter and PWM valve, and disc speed can be closed by a motor controller, but deposition, placement, and fruit set are still measured offline (Lan et al., 2017; Chen et al., 2021; Liu et al., 2024). The reviewed systems report swath and CV, not a real-time agronomic variable. Spray pollination reports fruit set around 86% in a ground arm study, but aerial dose–fruit-set relationships are rarely reported (Jin & Han, 2024).

**Why it matters.** A “commercial” sprayer can be precise at the nozzle while the field result remains variable. The control chapter cannot close the agronomic loop without a sensing model, and the configuration chapter cannot claim task performance from actuator specifications.

**Possible direction.** Couple a deposition/placement sensor (or a validated model) with the mechanism controller; report the agronomic variable separately from the actuator variable. For pollination, establish a dose–fruit-set curve before comparing mechanisms.

**Link to Chapter 3.** Section 3.1; Table 3-1.

## G3. Unidirectional contact lacks in-flight contact-state and force validation

**Evidence.** Pruning is well characterized on the ground: 85–97% cut success, 0.5–2.5 s per branch, branches up to 25 mm (Zahid et al., 2021). Aerial pruning is limited to a cross-domain demonstration (Molina & Hirai, 2017). For flight, the contact state (approach, touch, cut, retract) and the reaction force are rarely measured; most systems rely on position control and open-loop tool actuation.

**Why it matters.** A unidirectional tool can complete a cut on the ground with a stiff base; on a flying base, the same tool may push the platform away or bounce off the branch. Without contact-state estimation, the controller cannot distinguish “not yet reached” from “cut completed.”

**Possible direction.** Add a lightweight contact-force or current signature to the tool, and validate a contact-state estimator in flight. Report the reaction force and the platform attitude deviation together with cut success.

**Link to Chapter 3.** Section 3.2; Table 3-2.

## G4. Bidirectional contact is payload-, workspace-, and throughput-limited

**Evidence.** Ground harvesting reaches 76–94% at a few seconds per fruit, while the aerial pear prototype reaches 59–75% at 18–32 s with a clamp below 30 N (Zhang et al., 2025; Yu et al., 2026). The aerial continuum arm weighs 1.8 kg and carries less than 0.8 kg (Peng et al., 2025); TreeSpider is 1.2 kg with 10 N retention (Romanello et al., 2026). The aerial platform is therefore an order of magnitude below the spraying payload (10–40 L).

**Why it matters.** The gap is not a single controller tuning problem. Increasing grasp force, workspace, or speed adds mass, which reduces payload and endurance; the configuration trade-off must be solved before control can be evaluated at agricultural throughput.

**Possible direction.** Treat payload ratio, workspace access, and cycle time as a three-objective configuration problem. Report the Pareto front for a given platform class, and separate “capability demonstration” from “throughput demonstration.”

**Link to Chapter 3.** Section 3.3; Table 3-3; Figure 3-1c.

## G5. Composite interaction lacks a common description and control co-design

**Evidence.** Harvesting is composite when a gripper constrains the fruit and a cutter or twist detaches it; grip-and-cut pruning is composite when a clamp holds the branch and a saw cuts it (Molina & Hirai, 2017). The reviewed systems describe these as task sequences, not as a constrained process with a shared state. There is no common notation for the transition from grasp to detachment.

**Why it matters.** If composite interaction is treated as a sequence of separate modes, the controller may switch at the wrong instant, and the mechanism may release or clamp before the task is complete. The classification becomes a list of contact situations rather than a design tool.

**Possible direction.** Define a composite-interaction state machine with guarded transitions (constraint established, detachment initiated, target released) and validate it on at least one harvesting and one pruning case. Report the transition time and the failure mode at each guard.

**Link to Chapter 3.** Section 3.3; Figure 3-1a.

## G6. Evaluation is not comparable across modes and environments

**Evidence.** Success rates are reported per attempt, per reachable target, or per detected fruit; cycle time is reported per fruit, per cluster, or per branch; laboratory, greenhouse, and field results are mixed (Zhang et al., 2025). A “59% success” can mean navigation success, grasp success, or detachment success.

**Why it matters.** The review cannot rank mechanisms, and the reader cannot tell whether a difference is due to the mechanism, the crop, or the test protocol.

**Possible direction.** Adopt the benchmark proposal below (moved from the former Chapter 3 Table 3-6). Report the mode, environment, denominator, and sample size with every value. The table is a proposal for Chapter 5, not a claim of consensus.

### Proposed evaluation benchmark (to be numbered in Chapter 5)

| Metric | Definition | Proposed target | Applies to | Basis |
|---|---|---|---|---|
| Task success | Successful operations / attempts | ≥90% for contact tasks | Contact | Reported ground systems 76–94%; aerial 59–75% |
| Cycle time | Time per fruit, cut, or coverage pass | ≤10 s/fruit; ≤5 s/cut | Contact | Ground harvesting 2.8–126.7 s; aerial 18–32 s |
| Damage | Damaged fruit / total fruit | ≤2% | Contact | One strawberry system reports 23% damage |
| Workspace access | Reachable targets / total targets | ≥80% of canopy targets | Contact | Dense-canopy access ~40% reported |
| Payload ratio | Payload / takeoff mass | ≥0.35 | All | Spraying platform range |
| Swath and deposition | Effective swath; CV | 4–10 m; CV ≤20% | Non-contact | Spraying reviews |
| Maturity | Commercial / field / laboratory | At least field-validated for deployment | All | Figure 3-1 |
| Cost | Cost per hectare or per operation | Application-specific | All | Adoption constraint |

**Link to Chapter 3.** Section 3.5; Tables 3-1—3-3.

## Summary for Chapter 5

The configuration side contributes five gaps: a qualitative design map, an open agronomic loop for non-contact tasks, missing in-flight contact validation for unidirectional tasks, a payload–workspace–throughput limit for bidirectional tasks, and no common description for composite interaction. The evaluation benchmark is the cross-cutting sixth gap. These are review-level gaps, not claims that no solution exists; each has a concrete validation path and a link to the Chapter 3 evidence.
