# Research Paper Selection — Semester Week 14 (A level)

## Title

PSE: Analyzing Long-Horizon LLM Agents by Decomposing Tool Use into Planning, Selection, and Execution

## Authors

- Lang Cao
- Hanbing Liu

## Original Public Release Date

November 26, 2026

## Paper Link

https://arxiv.org/abs/2611.36134

## Relevance and Technical Contribution

This paper studies how LLM agents perform complex tasks using tools.

The authors introduce PSE, an evaluation framework that divides agent tool use into three components: planning, selection, and execution.

The researchers replace one component with a weaker language model while keeping the other components unchanged. This helps identify which component has the greatest impact on task success.

The results show that planning is especially important for successful agent execution.

I selected this paper because it is directly related to my AI Smart Personal Planner. My agent also creates plans, selects tools, executes actions, and uses intermediate results.

## Figure, Algorithm, or Experiment to Explain

I plan to explain the PSE component replacement experiment.

The experiment compares the effects of changing the planning, selection, and execution components separately.

I will explain how this method helps identify weaknesses in LLM agents and why effective planning is important for completing multi-step tasks.