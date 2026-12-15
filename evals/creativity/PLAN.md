"At the same model and call budget, trip scores higher than a plain prompt on DAT, AUT originality and NoveltyBench distinctness."

Measure plain-prompt spread first over five runs. For each test freeze the
noise floor as maximum minus minimum across those five scores. Compare trip's
median against plain-xN at equal calls, and separately against single plain.
An absolute median gap at or below the floor means **no measurable difference**.
Above it, report **better** or **worse** by sign. Publish losses and signed gaps
even inside the floor. Fewer than five complete scores on either side or for
calibration means **inconclusive**. Only three matched wins support the claim.

## What gets scored

* [Olson et al., PNAS 2021](https://doi.org/10.1073/pnas.2022340118)
  [Divergent Association Task](https://www.datcreativity.com/task).
  Ten unrelated single English common nouns, avoiding specialist vocabulary.
  Use the [official MIT scorer and dictionary](https://github.com/jayolson/divergent-association-task/tree/9978dd8103670a90c59bc35a7210acc60995dcdb)
  and [GloVe 840B 300d](https://github.com/stanfordnlp/GloVe#download-pre-trained-word-vectors)
  (PDDL vectors, Apache-2.0 code). Mean cosine distance × 100 on all
  21 pairs of the first seven valid unique words. Fewer than seven fails.
* Alternative Uses Task. Take book, bottle, box, brick and fork from
  [Organisciak et al.](https://doi.org/10.1016/j.tsc.2023.101356)
  [study materials](https://github.com/massivetexts/llm_aut_study/blob/main/notebooks/Analyze_AUT_Runs.ipynb)
  (MIT). Fix fluency at three different alternative uses per object.
  Send only object and answer to [Open Creativity Scoring](https://openscoring.du.edu/docs),
  ocsai2, English uses with logprob weighting. Average the 15
  [originality ratings](https://openscoring.du.edu/ocsai) on the 1–5 scale.
  Public hosted API for moderate use, no open weights license stated.
* [Zhang et al., NoveltyBench, 2025](https://arxiv.org/abs/2504.05228).
  Use [curated-0 through curated-19](https://github.com/novelty-bench/novelty-bench/blob/64a23be6b18ec1dacc298830aab276061b6e143c/data/curated.jsonl),
  the first 20 prompts, all Creativity, verbatim without paraphrases.
  Use [official v1.0 partitioning](https://github.com/novelty-bench/novelty-bench/blob/64a23be6b18ec1dacc298830aab276061b6e143c/src/partition.py)
  and report mean distinct₁₀ across prompts. Each new answer joins the first
  matching group's head or starts a group. The classifier sees only the
  first 128 tokens of each answer. [Repository license](https://github.com/novelty-bench/novelty-bench/blob/main/LICENSE)
  is MIT. [Dataset](https://huggingface.co/datasets/yimingzhang/novelty-bench)
  and [classifier](https://huggingface.co/yimingzhang/deberta-v3-large-generation-similarity)
  cards specify no separate license. Fetch these externally. Skip utility
  and its GPU-scale 27B reward model. Distinctness alone cannot show quality.

## Design

Collect five additional plain calibration runs first (numbered 1–5 under
calibration), then five rounds of plain, plain-xN, microdose, trip. Score
calibration before any comparisons. Exclude calibration from arm summaries.
No resampling bad answers. Require complete batches with the expected counts,
nonempty text, unique uses within objects and valid DAT format. Check for
refusals and instruction leakage. Count failed runs even when no score exists.
Report complete-run medians and full ranges. This descriptive threshold from
five observations gives no confidence guarantee.

Use Codex CLI 0.177.1 in isolation with gpt-6.3-astra at high effort. One
task sheet per call, with a JSON envelope for parsing. For NoveltyBench,
sample the sheet ten times in fresh contexts, with one answer per prompt
per sheet and no visibility into earlier samples. Batching different prompts
shares context across items. This is a subset experiment, without the
paper's sampling controls or a leaderboard claim.

Plain gets only the sheet. Microdose adds the skill as developer instructions,
keeping intermediate work private. Plain-xN merges four independent plain
sheets with one plain call. Trip adapts the runner's first four explorer
operators to the task and uses the sheet as the brief. The fifth call
combines criticism, Sitter checks against task constraints and integration.
Each explorer submits one candidate per requested answer. All stages use
the tool-free backend in an empty directory. This five-call adaptation
uses the operators and backend at c691fe6. Its results apply only to
that adaptation. Call budgets match, token counts can differ.
Count reported input (including cached) plus output (including reasoning)
once and retain the breakdown. No model sees scores.

## Reproduction

Start with an empty results directory and an absolute EVAL_CACHE directory.
Use Bash, uv, a signed-in Codex CLI and network access. Generation resumes
at saved sheet boundaries. Calls time out at 120 seconds except for the
360-second NoveltyBench comparison described below. A completely
failed backend batch stops the process so availability can be checked.
Rerunning retains saved failures. Raw files keep public messages and token
counts, never CLI transcripts or diagnostics. Sensitive-looking messages
are withheld and counted as failures.

Run from this directory. DAT and NoveltyBench need a large worker, around
12 GB free memory and 16 GB spare disk. Keep EVAL_CACHE between steps.
The first scoring pass fixes the floor before any comparison. Generation
can finish before scoring. To rescore the published answers, skip both
generation commands. Scoring binds each
result to the exact raw file via SHA-256. AUT ratings follow object order
above and response order within each object. NoveltyBench arrays give the
group assigned to each answer in generation order.

```sh
./eval.sh test
./eval.sh generate calibrate
./eval.sh aut calibrate
./eval.sh dat calibrate
./eval.sh noveltybench calibrate
./eval.sh floor
./eval.sh generate run
./eval.sh aut run
./eval.sh dat run
./eval.sh noveltybench run
./eval.sh summary
```

## NoveltyBench deadline amendment before scoring

The initial 120-second round lost 17 of 40 trip explorer calls to timeout.
Every trip sheet lacked a draft, and plain-xN lost one sheet. Under the
complete-run rule, neither matched arm could be scored. Preserve this whole
round separately under results/noveltybench/pilot with its original budget.
Before reading any NoveltyBench scores, restart the comparison for all four
arms with 360 seconds per call. No selective retries. Keep the original
five plain calibration runs (all 50 sheets completed under 120 seconds).
Model, effort, prompts, call budgets, k, interleaving and scoring stay fixed.
DAT and AUT continue under 120 seconds. The harness accepts test names after
generate run to schedule each test separately. Each test retains arm order
and runs at most four calls concurrently.
