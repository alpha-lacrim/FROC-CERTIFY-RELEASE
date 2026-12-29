# Shared-annotation certificates for operating-budget detection comparisons

This retrospective method measures sensitivity to hypothetical edits.

## 1. Scope

The endpoint measures the best feasible cutoff on a fixed candidate set. Simultaneous revisions use the same reference objects across all model runs.

## 2. Contract and definitions

Fix the image universe, detector outputs, classes, scores, score ties, native
postprocessing, retained-candidate floor and cap. Within each image, process
candidates in the canonical stable descending-score order. A candidate selects
the available same-class reference with greatest IoU, resolving equal IoU by
the stable reference order; it matches only if IoU reaches the fixed cutoff.
Surviving references retain their relative order after edits. There are no
crowd, ignored-region, many-to-one or annotation-dependent candidate rules.

Let j index whole-score prefixes, including reject-all. Let T(j) and F(j) be
the integer cumulative TP and FP counts, and N the reference count. At an
integer FP budget B, define

    C(B) = max{T(j): F(j) <= B},       R(B) = C(B)/N.

For B<0 set C(B)=0 only as a lower-bound convention; reject-all is the operational
policy at nonnegative budgets. Use B=floor(b*n_images) for FP/image budget b.
N=0 recall is undefined. Whole ties enter together; no interpolation is allowed.
Both T and F are nondecreasing in j. Define j_b as the last prefix with F<=b.

An edit scenario inserts a references and deletes d original references, with
a+d<=k, d<=N and N'=N+a-d>0. New references may occur on previously negative
images. A relocation or class change costs a deletion plus an insertion. These
are hypothetical scenarios, not asserted corrections to clinical ground truth.

## 3. Lemma: a reference edit changes at most one greedy TP indicator

Under the contract above, one reference insertion changes at most one candidate
from unmatched to matched and never changes a matched candidate to unmatched.
A deletion has the reverse property. The candidate-to-reference assignments
themselves may change along a long chain.

**Proof.** Consider the baseline and insertion-augmented matchers at the same
step. Until a formerly unmatched candidate becomes matched, the augmented set
of available references equals the baseline set plus one extra reference e.
If the next candidate does not prefer e to its baseline choice, both make the
same choice and preserve this invariant. If it selects e instead of a baseline
reference g, both candidates are matched; the new extra available reference is
g. If the baseline candidate is unmatched and accepts e, exactly one TP bit is
gained, the remaining available sets become identical, and all later decisions
are identical. If e is never accepted by an unmatched candidate, no TP bit
changes. Fixed preferences and stable tie orders make these cases exhaustive.
An edit affects only one image; the other images' bits are unchanged. Reversing
the insertion proves deletion. Repetition gives at most a upward and d downward
bit changes under a edits and d deletions. This proof applies at every prefix
simultaneously, including endpoints of score ties. QED.

This is a specialization of familiar resource monotonicity in serial allocation,
not a claim of a new general matching principle. See, for example, the
[resource-monotonic serial-allocation analysis](https://people.duke.edu/~aa88/matchingconference/Klaus.pdf).
The important application is that reference edits have a *sparse TP-loss trace*
even when their assignment chain is long.

## 4. Theorem: FP-budget transport bounds

For the fixed detector, any allowed scenario satisfies

    max(0, C(B-d)-d) / N' <= R'(B)
                              <= min(N', T(j_(B+a)) + min(a,F(j_(B+a)))) / N'.

The left side is zero when B-d<0. These are conservative bounds, not guaranteed
attainable endpoints for the observed geometry.

**Proof.** At every fixed prefix, the lemma gives T-d<=T'<=T+a and
F-a<=F'<=F+d. A baseline prefix feasible at B-d remains feasible at B, and its
changed TP count is at least max(0,T-d); selecting the baseline optimum proves
the lower bound. Conversely, a changed prefix feasible at B must have baseline
F<=B+a. At that prefix at most min(a,F) old FP indicators can become TP, so
T'<=T+min(a,F), also T'<=N'. Both T and F increase along the baseline curve,
therefore the last eligible baseline prefix maximizes this upper expression.
Dividing by the common positive N' proves the claim. QED.

The horizontal budget change is essential. Take a high-score FP followed by
two lower-score TPs on different references. At B=0 the original ceiling is
zero. Insert a matching reference for the leading FP: the entire three-candidate
prefix becomes feasible and sensitivity becomes one. A vertical k/N adjustment
alone is not a valid FROC guarantee.

## 5. Run means, paired rankings and domain gaps

Let L_mr(a,d;B) and U_mr(a,d;B) be the bounds for detector m, run r. Use fixed
nonnegative run weights summing to one within each detector. For a declared
(a,d), average the lower/upper endpoints over runs *before* minimizing or
maximizing over edit-type allocations. All runs see the same reference count
N' and the same a,d. Every actual shared annotation scenario is then inside
the resulting family envelope by termwise inequalities.

For A-B, a valid paired envelope is

    min_(a,d) [mean_r L_Ar(a,d;B) - mean_s U_Bs(a,d;B)],
    max_(a,d) [mean_r U_Ar(a,d;B) - mean_s L_Bs(a,d;B)].

Again a,d are shared across detectors. The unknown edit locations are still
relaxed, so this is not a sharp joint-geometry optimizer. A strictly positive
lower endpoint certifies the observed mean ordering under the declared budget.
Losing a certificate does not demonstrate that a reversal can occur.

For an external-only annotation perturbation, subtract the external upper
endpoint from the unchanged internal mean recall to obtain a lower bound on
the domain gap. A positive value rules out explanations of that gap requiring
only the allowed number/type of external annotation edits, conditional on all
other fixed aspects of the evaluation. It does not estimate how many errors the
annotations actually contain or identify the mechanism of acquisition shift.

## 6. Exact shared-reference deletion audit

For each reference subset S of size q in {1,2}, delete S in a temporary in-memory
copy and rematch its affected images with the canonical matcher. Never edit
the original annotations. By the lemma, record at most q lost TP score-group
indices; a padding value denotes no loss. For prefix j, let ell_S(j) count lost
indices at or before j. The changed cumulative counts are exactly

    T_S(j)=T(j)-ell_S(j),       F_S(j)=F(j)+ell_S(j).

Binary search the last prefix with F_S<=B and return T_S/(N-q). For subsets
spanning distinct images, combine cached local losses. For two references in
one image, rematch them jointly: singleton effects are not generally additive.
For example, one candidate compatible with either of two references loses
nothing when either alone is removed, but loses its TP when both are removed.

Use exactly the same S for all runs and both detectors. Average the run-specific
endpoints for that S, subtract detector means if needed, and only then take
the minimum/maximum over S. Enumeration covers the entire declared finite
scenario set, so these endpoints are attainable *within that hypothetical
deletion model*. Independent per-run extrema form a relaxation; their endpoint
differences need not correspond to any common annotation set. Combining the
baseline with q=1,2 extrema yields the corresponding at-most-two-deletion set.

The protocol changes labels only for a diagnostic calculation in memory. An
extremizing scenario is not a proposed clinical relabeling, and no patient or
image identifier from the subset census is published.

## 7. Nonredundancy theorem

Even the two complete marginal FROC curves do not determine the exact shared
annotation sensitivity of their difference.

**Construction and proof.** Let an image have disjoint references g1,g2.
Detector A scores exact copies of g1,g2 at 0.9,0.8. Detector B scores exact
copies of g2,g1 at 0.9,0.8. At B=0 both full FROC curves have successive
(TP,FP)=(0,0),(1,0),(2,0), and both geometric matching ranks equal two.
Deleting g1 gives A zero budget-feasible TPs and B one; deleting g2 reverses
this. Since N'=1, the exact paired sensitivity difference ranges from -1 to 1.
In the comparison A versus an identical copy of A, all marginal FROC curves,
geometry ranks and historical count summaries are the same, but the paired
difference is zero under every common deletion. Thus marginal curves and
matching counts cannot recover the shared-subset audit. QED.

This construction proves an information distinction. Clinical utility and priority remain separate questions.

## 8. Complexity and statistical limits

With U score groups, J operating budgets, R runs and S_q=binomial(N,q) subsets,
endpoint reconstruction costs O(R*S_q*J*q*log U) after the loss traces are known.
The current implementation stores O(R*S_q*J) endpoint values privately.
Local matching is memoized by image and deleted local subset, reducing repeated
work on cross-image pairs. This is exhaustive enumeration with a reusable
sparse trace, not a polynomial-time solver for unbounded q; S_q is combinatorial.
The implementation deliberately supports only q=1,2 for the exact census.

Universal envelopes enumerate O(k^2) insertion/deletion allocations for each
k. Each allocation uses binary search of existing integer count curves, without
image inference or new assignment optimization. The current implementation
preserves every allocation rather than relying on an unproved reduction.

Joint observation/run bootstrap intervals describe sampling variation of the
universal envelope endpoints. Internal sampling units are known patients;
external units are images because patient linkage is unavailable. The same
checkpoint multiplicities are used across cohorts, independent between detector
families. Nonlinear envelopes and paired domain contrasts are recomputed within
each draw. Edit units in a draw are observation copies, not original subjects.
Undefined zero-reference draws are retained and counted. Intervals are marginal,
not simultaneous, and are not finite-sample coverage or clinical-error guarantees.
The exact deletion census is conditional on the observed cohort/runs and has
no claimed observation-sampling CI in this version.

