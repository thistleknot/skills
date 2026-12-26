---
name: offline-rl
description: Off-policy offline reinforcement learning pipeline for training a student model from stored teacher rollouts with importance weighting and effective-sample-size gating.
---

```mermaid
flowchart TB
    subgraph A["Pipeline A: Generate and score experience"]
        Prompts["Training prompts"] --> Teacher["Frozen stronger model<br/>Behavior policy"]
        Settings["Fixed sampling settings"] --> Teacher
        Teacher --> Rollout["Sample reasoning trace and answer"]
        Teacher --> Probability["Record actual behavior<br/>log probability"]
        Rollout --> Verifier["Independent verifier"]
        Verifier --> Reward["Assign reward"]
        Rollout --> Dataset["Stored rollout dataset<br/>Keep successes and failures"]
        Probability --> Dataset
        Reward --> Dataset
    end

    subgraph B["Pipeline B: Off-policy RL"]
        Dataset --> Batch["Sample a training batch"]
        Batch --> Student["Student model<br/>Trainable target policy"]
        Student --> StudentProbability["Score stored tokens<br/>under the current student"]
        StudentProbability --> Ratio["Compute importance weight<br/>Student sequence probability<br/>divided by behavior sequence probability"]
        Batch --> Ratio
        Ratio --> Gate{"Weights finite and<br/>effective sample size sufficient?"}
        Gate -->|No| Blocked["Stop updates<br/>Insufficient behavior-target overlap"]
        Gate -->|Yes| Objective["Reward-weighted policy-gradient loss<br/>Treat importance weights as constants"]
        Batch --> Objective
        Objective --> Update["Backpropagate<br/>Update student weights only"]
        Update --> Student
    end

    subgraph Evaluation["Held-out evaluation"]
        Update --> Evaluate["Student generates its own answers<br/>Evaluation only"]
        HeldOut["Held-out prompts"] --> Evaluate
        Evaluate --> Check["Independently measure<br/>correctness and reward"]
    end
```

**Pipeline A generates and scores rollouts with a frozen stronger behavior policy; pipeline B updates the student using an off-policy, reward-weighted policy gradient.** [empirical:cited: Sutton & Barto, *Reinforcement Learning*, 2018, importance sampling and policy gradients]

**Behavioral spec:** generate → verify → store → reweight → update → evaluate.

This uses full-trajectory importance sampling as the simplest explicit formulation, not a recommendation for production-scale LLM training.

## Contract

- **[observed] Your design → assigns → rollout generation to a separate stronger model.**
- **[inferred] Pipeline A → stores → the actual sampling probabilities and independently derived rewards.**
- **[inferred] Pipeline B → updates → student weights while the behavior model stays frozen.**
- **[syllogism] Importance weighting lets B optimize its own expected reward using A’s rollouts, subject to coverage and estimator variance.** [empirical:cited: Sutton & Barto, 2018]

### Required conditions

- Teacher and student use the same tokenizer, action space, and permitted input context.
- Behavior probabilities reflect the **actual sampling procedure**, including temperature and other transformations.
- Behavior sampling covers every sequence to which the student assigns positive probability.
- Preserve unsuccessful rollouts; correctness filtering would change the sampling distribution.
- Use a finite horizon and a declared ending rule.
- When translating another harness's conversation logs (agy, Claude, Codex) into RL training data for the target harness, treat the translation layer as a filter: drop or flag trajectories that invoke tools unavailable in the target harness — training on those teaches actions that cannot execute there. (AHA-20261224-020)

Coverage and correct behavior probabilities are necessary for this importance-sampling formulation. [empirical:cited: Sutton & Barto, 2018]

## Pipeline A: generate the experience

```text
FUNCTION collect_behavior_rollouts(
    prompts,
    frozen_behavior_model,
    fixed_sampling_settings,
    independent_verifier,
    rollout_budget,
    maximum_tokens
):
    dataset = empty collection

    FOR each prompt IN prompts:
        REPEAT rollout_budget times:
            prefix = prompt
            generated_tokens = empty sequence
            behavior_log_probability = 0

            FOR each generation step UP TO maximum_tokens:
                behavior_distribution = actual_sampling_distribution(
                    frozen_behavior_model,
                    prefix,
                    fixed_sampling_settings
                )

                token = sample(behavior_distribution)

                behavior_log_probability += log(
                    behavior_distribution[token]
                )

                append token TO generated_tokens
                append token TO prefix

                IF token is end_of_sequence:
                    BREAK

            reasoning_trace, answer = parse(generated_tokens)

            reward = independent_verifier.score(
                prompt,
                reasoning_trace,
                answer
            )

            store IN dataset:
                prompt
                generated_tokens
                behavior_log_probability
                reward
                ending_reason
                behavior_model_and_sampling_configuration

            # Keep every sampled rollout, including incorrect answers.
            # Do not change the stored sequence after scoring it.

    RETURN dataset
```

## Pipeline B: learn from that experience

The objective is **expected verified reward under the student**, not agreement with teacher tokens. [empirical:cited: policy-gradient objective, Sutton & Barto, 2018]

```text
FUNCTION train_student_off_policy(
    student_model,
    behavior_dataset,
    optimizer,
    update_budget,
    batch_size,
    minimum_effective_sample_size
):
    REPEAT update_budget times:
        batch = sample_uniformly(behavior_dataset, batch_size)

        student_log_probabilities = empty collection
        importance_weights = empty collection
        rewards = empty collection

        FOR each rollout IN batch:
            student_log_probability = sum_log_token_probabilities(
                student_model,
                rollout.prompt,
                rollout.generated_tokens
            )

            log_importance_ratio =
                student_log_probability
                - rollout.behavior_log_probability

            importance_weight = stop_gradient(
                exp(log_importance_ratio)
            )

            append student_log_probability
                TO student_log_probabilities
            append importance_weight TO importance_weights
            append rollout.reward TO rewards

        effective_sample_size =
            square(sum(importance_weights))
            / sum(square(importance_weights))

        IF any importance weight is nonfinite:
            RETURN "Blocked: unstable off-policy weights"

        IF effective_sample_size < minimum_effective_sample_size:
            RETURN "Blocked: insufficient behavior-target overlap"

        loss = -mean(
            importance_weights
            * rewards
            * student_log_probabilities
        )

        optimizer.zero_grad()
        backpropagate(loss)
        optimizer.step()

    RETURN student_model
```

## What is trained?

| Component | Updated? |
|---|---|
| Stronger behavior model | No |
| Pipeline A’s sampling settings | No, in this version |
| Independent verifier | No |
| Student model weights | **Yes, through off-policy RL** |

**The teacher’s log probability is a correction term, not an imitation target.**

### Limits that matter

- Full-sequence importance weights can have extreme variance for long responses. [empirical:cited: Sutton & Barto, 2018, trajectory importance sampling]
- Do not silently clip or normalize weights and claim the same unbiased estimator; those modifications change its statistical properties. [empirical:cited: importance-sampling derivation]
- If reward is constant across every possible response, the expected reward gradient is zero; “all stored examples are correct” does not establish that condition. [empirical:cited: derivative of a constant expected reward]

**Validate B on held-out prompts using B’s own generated answers; those are evaluation rollouts, not a requirement to use student rollouts for training.** [colloquial]

**Sprawl review: nothing to collapse.**
