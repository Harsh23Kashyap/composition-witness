# Composition Witness

In a sealed, authored, noiseless three-module additive model, marginal exposure to every target module is insufficient to determine every target sum. A query-specific linear certificate can retain valid targets that a global full-rank requirement rejects.

Across 25 designs, three fixed effect worlds and 26 targets each (1950 contexts), presence-only releases 1788 targets, including 873 ambiguous ones. Its released point fit differs from authoring truth in 582 cases. Full rank releases 624, all determined, but withholds 291 of the 915 determined targets. The query audit certifies those 915 and provides two compatible explanations with different target effects for the remaining 1035.

All point fits reproduce training aggregates exactly. Their predictions differ from authoring truth for 690/1950 targets; 345 ambiguous targets happen to match truth. Correctness in one authored world is weaker than uniqueness across every model compatible with the observations. The all-zero world is deliberately retained to illustrate this difference.

The extension uses the established row-space estimability criterion, not a new mathematical theorem. It returns weights λ satisfying Aᵀλ=q, or a null direction h with Ah=0 and qh≠0. An illustrative compatible pair is not a confidence interval, bounds or guaranteed bracket around truth. All coefficients are unconstrained real values.

An independently implemented determinant checker verified each result, exact certificate, compatible witness and truth comparison. Seven known answers, six planted corruptions, five malformed inputs and five invariances across all 1950 contexts passed. Replay bytes matched SHA256 6e39b43c9659e439d6889d29aff0ae79b5160376d94ef5a942d892d1bed37f52. The prospective seal is in inputs/seal.json; no protocol or input deviation was required. Replay used the same interpreter; no fresh environment was tested.

This is an original linear specialization of the aggregate-only additive setting in Pruthi and Jensen (CLeaR 2025), not a paper benchmark reproduction. No upstream code, neural training, PEHE evaluation, ordinary observational causal identification, query planner, factory, real workload or unseen-feature generalization was run. Paired whole-system potential outcomes are authored and noiseless. No statistical interval or population rate is inferred from these dependent finite designs. The result does not contradict the paper's identification guarantees under its assumptions, including overlap.
