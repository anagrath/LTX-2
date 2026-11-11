# Local LTX work on Ripper3

LATEST COUNTING REVIEW November11: Shorter Pauses v7 generated on owner request.
Shared/Videos/JE/YouTube/Audio/Baby JE - Counting to Five - Shorter Pauses v7.wav
and .m4a. Fresh native155s/seed220,41.1s render; no timing edits/prior audio.
Prompt216tokens, asks shorter0.2s word gaps; exact timing is not guaranteed.
Full Whisper and focused Granite recover complete intro/outro and final counts.
Raw ASR disagreements preserved in local-records/counting-shorter-pauses-v7-20261111.
Await owner listening approval; do not start LTX or other episodes. v6 rejected.

LATEST OWNER FEEDBACK/CLEANUP November11: Fresh ACE v6 pauses are TOO LONG;
not approved. Next native counting take needs shorter word-boundary pauses,
normal pronunciation, no time stretching. Do not generate during cleanup.
Shared project now /mnt/mongo-raid/shared/Videos/JE/YouTube, Audio/ + References/.
Existing adult JE movies remain in parent JE. On explicit owner instruction,
all42YouTube scratch roots (baby-je-*, je-preschool-*, je-counting-*) were deleted,
with completed project queue receipts and temporary previews. Older scratch paths
below are intentionally gone. Use saved Git prompts/settings in
local-records/counting-fresh-ace-v6-20261111 for the next fresh run. Cleanup audit:
local-records/youtube-cleanup-20261111/manifest.json. Shared assets were moved
from existing shared folders only; no scratch runs promoted. Counting only;
owner audio approval still required before video or other episodes.

CURRENT SELECTED REVIEW: Fresh ACE v6,165s,selected trial5/seed219. Entirely NEW
native song with full intro,7sections and full goodbye; no prior audio reference,
cover/codes or post-generation timing edits. Native WAV byte identity verified.
Shared/Audio/Music/Baby JE - Counting to Five - Fresh ACE v6.wav/.m4a; opened on Mac.
223token complete formatted prompt fits256token DiT limit. Evidence:
local-records/counting-fresh-ace-v6-20261111 and scratch fresh-research-prompt project.
Whisper recovers full intro; Granite differs on final me; blind acoustic CTC also
reads ME. Raw disagreements retained. Both recover complete outro and counts are
checked. Do not claim subjective listening/naturalness verification. OWNER AUDIO
APPROVAL STILL REQUIRED. Other episodes/video on hold; older v4/v5 REJECTED.

LATEST OWNER DIRECTION November11: V5 IS ALSO REJECTED. Generate a COMPLETELY NEW
ACE song from original successful music prompt, with full spoken intro/outro and
explicit three-year-old audience / word-segmentation rationale. Normally spoken
words, audible pauses: Today. We, are, going, to, name, numbers. No prior song,
voice reference or planner codes supplied for this attempt; no reuse, cut-and-pause
or time-stretch fallback. Inputs outputs/ltx/je-counting-fresh-research-prompt-20261111.
Counting only; internal QA, then owner audio approval before other episodes/video.
Older v4/v5 ready-for-review notes below are superseded by rejection.

FOUND PROMPT TRUNCATION: ACE DiT limits the entire formatted instruction+caption+
metadata to256tokens. Expanded research prompt was354tokens and lost outro/no-
repeat directions and metadata. trial4 uses compact208token full conditioning;
check actual tokenizer counts, not caption word counts. Separate lyrics limit2048.
No model/context/runtime modification; native generation only. Evidence in
current project trial4/prompt-budget-check.json. Do not claim this fixes every
speech defect; still check complete generated wording and require owner listening.

CURRENT COUNTING REVIEW: Shared/Audio/Music/Baby JE - Counting to Five - Word
Pauses v5.wav/.m4a,142.38s. Pure silence insertion between normally spoken words;
no time stretching/pitch shift. Entire song PCM unchanged. Intro matches both
Whisper Large v3 and Granite5.0; closing matches Whisper, Granite expands function
words in one closing sentence (raw disagreement retained). Source sample identity
checks pass outside recorded2ms de-click gains. Evidence:
local-records/counting-word-pauses-v5-20261111. Owner listening still required;
other episodes and all video remain on hold. v4 is REJECTED.

LATEST OWNER CORRECTION November11: reject time-stretched Counting v4. Words must
retain normal pronunciation duration, with brief quiet gaps BETWEEN words. Ask
the AI to generate this delivery. Owner also explicitly permits clean audio-only
cuts and inserted silence between complete words, then fixed audio into LTX.
No time stretching or playback-speed changes. Check real cut boundaries for
clipped syllables; ASR word endpoints alone are unsafe. Counting ONLY; owner audio
approval still required before other episodes/video. Current native experiment:
outputs/ltx/je-counting-native-word-gaps-20261111. Older v4 notes below are rejected.

Counting audio v4 is ready for OWNER LISTENING, not approved for video:
Shared/Audio/Music/Baby JE - Counting to Five - Audio Review v4.wav/.m4a.
146.309833s. Fresh ACE trials failed wording checks; selected output rebuilds the
original complete ACE performance with pitch/formant-preserving whole-utterance
narration timing and two-second sentence pauses. Song PCM is unchanged. Both
bookends match the script in independent Whisper Large v3 and Granite5.0 checks.
Do not insert word gaps at raw ASR word timestamps: they can split syllables.
Check sentence boundaries against source energy and preserve natural articulation.
Full evidence local-records/counting-audio-v4-20261110 and scratch cadence-v4.
No subjective listening/owner approval is implied; other audio/video stays on hold.

LATEST OWNER QA RULE: counting ONLY until corrected; one episode audio at a time,
no batch generation/review. Internal full-script QA BEFORE owner QA: intro, all
song verses/counts, complete outro. Resolve missing/changed/extra words using
focused source checks and independent ASR. Known or unresolved substantive errors
block presenting audio as finished. Request clear gaps between narration words,
longer sentence pauses; the song may be faster. Never claim listening/cadence
verification from ASR alone. Owner audio approval remains mandatory before video.

LATEST OWNER CORRECTION: ALL three preschool audios need recreation because
English narration cadence is rushed and runs sentences together. The counting
pause patch was rejected. Generate whole ACE performances with slower clear
spoken narration, distinct word boundaries and full sentence pauses. Keep the
full explanatory INTRO and full OUTRO, plus song, in every performance.
AUDIO-ONLY project: outputs/ltx/je-preschool-audio-review-20261110.
MANDATORY: present complete audio to owner and wait for explicit audio approval
before ANY video generation. ASR/automatic checks do not authorize LTX. Do not
queue video or auto-chain a video run. Owner authorizes deleting rejected videos;
preserve references, scripts/settings and unrelated adult JE/FuLu work.


Latest owner review: counting needs a pause immediately after How many?, before
Count the balls with me. Owner confirmed that exact boundary. A deterministic
one-second post-production pause at5.208333s preserves the same ACE performance;
shift all later picture/graphics with it. New Shared/Videos/JE files include
`One Take - Pause v2`, landscape and portrait; previous versions retained for
review. Inputs/evidence: outputs/ltx/je-counting-pause-20261110. No model rerender
or changes to shapes/comparison. This version is for review, not owner approval.

Current owner brief, November10: rebuild all three preschool episodes (counting,
shapes, more/fewer) as ONE continuous ACE performance per episode, including the
complete explanatory introduction, song and closing. This supersedes native/TTS
bookend fallbacks and the appended More/Less closing experiment below. New inputs
are `outputs/ltx/je-preschool-one-take-20261110`, with protected voice/image refs.
Keep fixed audio throughout fresh visual-only LTX animation; deterministic
educational graphics follow. Owner authorizes deleting superseded generated
media after replacements validate; use the exact saved cleanup manifest, preserve
references/scripts/settings/evidence and all unrelated JE/FuLu/model files.


Owner rejected More and Less v1 because it lacked the requested explanatory
intro. Start over with an actual spoken introduction, then the song; a short
sung question does not fulfill this direction. Current revision inputs:
`outputs/ltx/baby-je-more-less-intro-v2-20261110-inputs`. Generate/check the spoken
dialogue first, then rebuild the fixed soundtrack and render fresh visual-only
footage. Intermediate native LTX speech-test picture is discarded; only its
audio may be used. All delivered text/graphics remain deterministic overlays.

Latest owner request: same episode format for more/less, using the existing
curriculum. Inputs: `outputs/ltx/baby-je-more-less-20261110-inputs`. Read-only
elfeet_dev evidence is saved there for Beginning Comparison and Compare Small
Quantities. Teach both more/fewer, obvious2:4 comparisons with reversed sides,
counting3:4, matching pairs, and the later size distraction (2 large versus4 small).
Spacing conservation is a supporting extension. Do not introduce subtraction
questions from the later comparison milestones. Use the same pure visual home
prompt and add all quantities/labels in post-production. The opening is a short
ACE sung question from the same performance; the unclear spoken trial is unused.

Latest owner request: make the same baby JE episode format for shapes, using
original general shape-recognition content rather than company curriculum data.
Inputs are `outputs/ltx/baby-je-shapes-20261110-inputs`; use its visual-plan.json
and render-job.json. Circle, square, triangle and rectangle drawings, side/corner
labels, rotation and uniform scaling are deterministic post-production graphics.
Keep the successful home reference and visual-only prompt. Long ASR initially
missed the circle verse and square opening; focused original-source checks
recovered them. Replacement verse takes remain unused. The shared QA reservation
delayed rendering; run-after-qa.py waits for normal release and never bypasses it.

Latest owner brief November10: recreate the entire counting soundtrack with
ACE (spoken introduction plus all song sections), then make a fresh audio-driven
LTX video. This explicitly permits a new song take; preserve earlier audio/video
versions. Current working evidence is
`/home/anagrath/ai/outputs/ltx/baby-je-complete-song-20261110-inputs`.

Owner correction November10: LTX must not render lettering or subtitles. All
intentional text is added separately with ffmpeg/deterministic graphics after
agreement with the owner. A negative prompt is not proof of compliance: inspect
the actual opening and each spoken section for burned-in generated text. Do not
accept a take with generated captions even if their wording looks correct. The
counting preamble v2 violated this rule and needs replacement; it is not approved.
The first new94-second fixed-audio take also generated captions and was rejected.
The13-second seed72 purely visual prompt test was clean in half-second samples.
For its full rerender use `visual-only-full-plan.json` / `render-job-clean.json`
in the current inputs directory. Keep script, subtitle prohibitions and audio
processing instructions out of these visual captions; describe the film scene.
Still inspect actual footage before delivery; the test is not a guarantee.

For the baby JE counting-song project, the owner selected landscape as the main
episode format and portrait for Reels. Use the supplied ACE-Step track as fixed
audio rather than generating music separately for each video window. Optional
`audio`/`width`/`height` jobs use `ripper3_audio_video.py`; see RIPPER3-RUNNER.md.
Keep the baby reference identity and home setting. Precise educational quantities
and labels are deterministic overlays aligned to the actual vocal recording.
Do not change the song or claim perfect lip sync from successful generation.

For future JE creative work, first read the canonical workflow and full examples
at `/home/anagrath/Code/elschema/helpers/marketing/JE-VIDEO-WORKFLOW.md`, linked from
that repo's MARKETING-WORKER.md. It covers clean-frame/new-scene image generation,
script sections and full prompt samples, A/B seeds, native audio, warm worker,
B-roll/source edits, review, final approval, Drive delivery and CSV updates. Older
creative notes below are history, not permission to restore an older script or
force every new video into a prior window count/duration. Current owner brief wins.

- Use this project's Python 3.14 `.venv` and pinned `uv.lock`. The CUDA runtime is
  isolated from GLM. Do not upgrade the system driver or alter the GLM target
  architecture/placement for LTX experiments.
- The user chose LTX for joint video and audio generation. Use native LTX audio
  first. Do not silently replace it with a separate TTS model. Qwen3-TTS was
  investigated but is not used in this test.
- Keep GLM serving. Before using the RTX, verify the draft model AND its dedicated
  worker are OFF using the existing draft CLI. Leave them OFF afterward.
- The current test is the "What ages does Elephant Learning cover?" FAQ from
  the Mac marketing records. On November 2 the user authorized rewriting its
  wording as a young adult influencer ("Hey, check this out, guys! I get asked
  ALL the time..."). Preserve factual claims, rather than the old exact words. The user
  selected the beach boardwalk scene, JE's coral top/navy leggings/red ball, and
  the supplied generated voice reference. The current test-case/scene/plan files
  are under `/home/anagrath/ai/outputs/ltx/elephant-reference-20261102/`.
- Source video: `/home/anagrath/Downloads/Generated Video October 21, 2026 - 10_49AM.mp4`.
  Its opening visual frames are faulty; use clean middle/end frames for identity.
  Do not overwrite source media or historical marketing records.
- `ripper3_baseline.py` runs the official distilled pipeline. `ripper3_je_dubit.py`
  experimentally composes the official Dub-It blocks with a separate image and
  audio reference, target length independent of the short reference, and optional
  per-window captions. This composition is not an upstream-supported CLI mode.
  Validate generated speech, appearance and joins; do not claim a perfect voice
  match or human approval from a successful render or ASR result alone.
- Keep inference mode around every custom generation path; otherwise autograd
  retains training buffers and can fill the GPU during text encoding. The CPU
  checks in `test_ripper3_je_dubit.py` cover this and the late-window voice reference.
- All media processing runs locally. Keep HF credentials outside Git. Commit
  code and useful measured results locally; do not push or publish advertising.

## Current rerender direction

The user reviewed Test 1: the reference voice did not match and delivery was too
calm/monotone. They explicitly requested a new version WITHOUT Dub-It, with
influencer-style acting and more playful ball interaction. Use
`ripper3_je_native.py` and `all-ages-native-playful-story-plan.json` for this pass.
Plain LTX-2.5 generates video AND audio; no LoRAs or reference-audio conditioning.
Keep Test 1 and source inputs intact. Deliver new media to the RAID5 share at
`/mnt/mongo-raid/shared/Videos` (Mac `/Volumes/Shared/Videos`), verify its hash,
and preserve GLM with drafting and RTX worker OFF. The user authorized deleting
the previous shared playful render after its validated replacement is ready,
and opening the replacement on the Mac using SSH. Use the
`all-ages-native-athletic-story-plan.json` and `je-boardwalk-athletic-anchor.png`
for the current revision: user requested an athletic, toned, trimmer adult build,
a light top and the same leggings.

## Local performance configuration

The native story runner encodes all window prompts in one encoder lifetime and
holds the CPU-offloaded streaming transformer through all denoising windows and
both stages. The upstream stage residency implementation was extended to retain
streaming wrappers; their bounded GPU pool still streams block weights, with
teardown/dispose at scope exit even on failure. Use `--compile` for upstream
block compilation. CUDA graph capture and reduce-overhead/max-autotune modes are
not enabled with CPU offload. Seven CPU lifecycle/signature checks passed.

The pinned optional `natten==0.21.7+torch2130cu132` wheel was installed into this
venv (no Torch/CUDA changes). Preserve it during environment synchronization:
`uv pip install --python .venv/bin/python --no-deps -f https://whl.natten.org
'natten==0.21.7+torch2130cu132'`. Do not assume NATTEN is faster than the Triton
fallback: measured results belong in `local-records/je-athletic-20261102`.
The original completed native run took 548.808s; the first complete compiled,
resident-streaming athletic render took 291.198s with the Triton decoder fallback.
Prompts/image and compiler-cache state differ, so this is an observed overall
comparison, not an isolated attribution of speedup to individual changes.

Owner next goal: 5-10 minute YouTube videos from the characters, potentially a
children's channel. See `local-records/je-athletic-20261102/optimization-audit.md`.
The NATTEN review render took 284.826s. Its opening has ASR-detected direction
leakage/repetition and a garbled question. The owner explicitly stopped a proposed
correction, asked to view this render, and requested discussion of optimizations;
do not start another render without further direction. Mac QuickTime playback
of the NATTEN file was verified.

## Progressive export for long videos (November 2)

The native runner now exposes `story_result` as a context-managed progressive
A/V stream. Its production path uses `split_decoded_chunks` and the existing
H.264 encoder's bounded one-slot CPU queue instead of collecting all decoded
RGB windows on the GPU. Inference mode and transformer residency surround actual
lazy consumption; generator closure on encoder/setup failure releases residency.
The splitter releases historical frame bodies and clones completed audio to CPU;
the encoder no longer pins its first full frame window for the whole video.
Decoder carry/overlap and crossfade algorithms are unchanged; pending decoded
video/audio tails already clone their small retained regions.

Completed audio is still collected in CPU RAM and concatenated before AAC muxing,
so host audio memory grows with duration (including concatenation peak). Video
export buffering is bounded by window/carry and the encoder's CPU queue; this
is not a claim that all pipeline memory is independent of duration (prompt
contexts/layout metadata still grow). No full GPU render or measured VRAM/speed
comparison has been run for this change. Do not claim a tested 5-10 minute render.

Validation: `.venv/bin/python -m unittest test_ripper3_streaming_output
 test_ripper3_je_dubit` passed 11 CPU checks, including weakref lifetime checks,
real synthetic H.264/AAC encode/decode, frame/audio ordering, existing overlap
blend/audio-crossfade equivalence, independent retained-tail storage, and
residency/inference/cleanup on consumer failure. `git diff --check` passed.

## Fork and November 2 optimized worker

The owner explicitly authorized a GitHub fork, pushing our work, delegated RAM
streaming, and all three subsequent optimizations: decoder compilation, auxiliary
model reuse, and a persistent worker. `origin` is now `anagrath/LTX-2`; `upstream`
is `Lightricks/LTX-2`. Work branch: `local/ripper3-python314-20261102`. Never push
our changes to upstream. Model weights, tokens, and generated media stay outside Git.

Use `RIPPER3-RUNNER.md` for commands and worker job JSON. Native defaults now use
`chunked_compile` decode and opt-in scopes retaining the video/audio decoder and
upsampler; `--no-keep-auxiliary-models` and `--decoder-mode chunked_eager` enable
comparison. `ripper3_ltx_worker.py` provides a local serial file queue, graceful
stop, retained models, and a bounded 512-MiB CPU cache of complete unenhanced prompt
batches. All jobs still check GLM drafting/RTX worker are off. No external service,
boot service, or architecture/placement change was installed.

All 24 relevant CPU tests pass. Two 145-frame GPU smoke jobs in one worker took
99.632s then 33.601s; exact prompt cache hit reduced prompt encoding from 38.301s
to 0.002s. Output decode checks passed. With all changes enabled, the 985-frame JE
benchmark took 231.450s (warm worker, fresh JE prompt encoding 32.466s), compared
with the previous 284.826s NATTEN run. Peak PyTorch allocation was 14,689,660,928
bytes versus 16,480,361,984 before. This is an overall sequential comparison, not
a controlled per-feature attribution. Automatic decode tile sizing changes with
resident models and allocator state; current warm worker chose 120-frame decode
tiles versus the prior 192, so reuse/compilation gains have memory tradeoffs.

## Current JE creative revision and budget A/B

The owner now authorized the next render after settling these changes:
excited rather than playful; slow confident speech; full chest resonance with a
higher speaking pitch, smooth rather than raspy; adult cropped coral top, very
fitted navy leggings, and a lean toned but curvy elephant silhouette. Remove
all stretching directions and quoted/example dialogue from acting descriptions.
Keep the 102-word FAQ's factual claims. The new prompt file is
`/home/anagrath/ai/outputs/ltx/elephant-reference-20261102/all-ages-native-confident-slow-story-plan.json`,
with `je-boardwalk-cropped-confident-anchor.png`. It uses 1369 frames (57.04s),
six 249-frame windows and 25-frame overlap, 576x1024/24fps/seed42. The added time
is intentional to slow speech; raw render time is not directly comparable to
previous 985-frame creative versions.

The owner explicitly requested timing the agent's next speedup. That change
makes single-GPU CUDA AUTO tiling count reusable allocator cache via
`cuda_allocatable_bytes`; live allocations, process cap, model allowance and
compiled safety reserve remain accounted for. Twenty-eight CPU checks passed
with CUDA hidden; four CUDA-budget tests use mocks. A matched short GPU A/B is
running: detached baseline worktree at16835ab imports old ltx-pipelines via
PYTHONPATH, while fixed uses this checkout. Same145-frame image/plan/seed, fresh
serial worker per condition, first job warmup plus two repeated jobs. Baseline
runs first; results are sequential, not randomized. Only after both succeed does
the fixed worker run the revised57-second creative. Driver/logs under
`/home/anagrath/ai/experiments/ltx-setup-20261102/decode-budget-ab/`.

The matched budget A/B completed: render-only final repeats25.594s baseline vs
24.586s fixed (~3.94% less elapsed), with more VRAM used for larger stable tiles.
Earlier repeated jobs32.950s vs24.536s include shape/compiler/allocator warmup;
do not advertise that average as steady-state speedup. Evidence is in
`local-records/decode-budget-ab-20261102/`. Both145-frame final clips passed full
A/V decode. Revised57.04s creative completed in296.479s and passed1369-frame decode
and contact-sheet review. ASR no longer detects opening direction leakage; it
omits one "we" and repeats "that" near the ending. The review video is
`/mnt/mongo-raid/shared/Videos/JE All Ages - Confident Slow Voice.mp4`.
A/B workers stopped after completion. The owner now delegated individual prompt
caching, safe queued extension prewarming and conservative checkpoint/reuse
implementation; no new GPU tests/renders authorized for that coding task yet.

## Latest owner review and CPU overlap experiment

The49.04s natural-cadence video rendered255.261s; startup+explicit prewarm+render
was303.773s. Delivered directly per owner: do not delay future requested review
playback for extra media checks. Owner then requested41s, no stretching, standing
talking instead of awkward walking, fuller covered bust and slimmer legs. New
reference/plan are `je-boardwalk-standing-41-anchor.png` and
`all-ages-native-standing-41-story-plan.json` in the same reference workspace.
Standing41.04s video: render221.555s, prewarm41.395s, complete pipeline273.273s.
It is in Shared/Videos as `JE All Ages - Standing - 41 Seconds.mp4` and was opened
on the Mac without new decode/ASR checks as requested. Do not claim subjective
quality approval until the owner reviews it. Both render drivers stop workers
after completion; GLM draft/RTX worker remain off.

User correctly observed serial prewarm only moves work earlier. Do not describe
it as true compute overlap or subtract preparation from end-to-end comparisons.
Per-caption CPU LRU, explicit and serial lookahead prewarm, and opt-in completed
scene artifact reuse are committed52d1c41. Whole-scene artifact reuse is not
partial-window continuation and reports zero model generation explicitly.

Actual CPU FP32 benchmark on3990X:16threads idleGPU50.59s/warm caption;32threads
with simultaneousGPUwork33.40s/warm caption (first27.62s),~71.9GiB peakRAM.
Not a controlled thread-count comparison because contention differs. GPU timing
logs show six-caption encoder forward2.262s and projection0.735s, while encoder
load26.155s and projection load4.692s dominate. No backgroundCPU production
encoding was enabled; benchmark outputs have not had GPU-conditioning/quality
equivalence verified. Next targeted proposal is immutable packed CPU source-weight
reuse and fresh per-build GPU buffers, avoiding repeated staging and preserving
GPU inference. Do not simply switch streaming ModelRegistry cache_weights on:
pinned-source construction mutates source entries toNone while consuming them.
Benchmarks/recommendation are in local-records/cpu-encoding-overlap-20261102.

## Prepared prompt weights and current 41-second reference

The owner authorized retained prepared weights, GPU timing and the next41s JE
video. `ripper3_ltx_worker.py serve --prepared-weights-cache-gib 32` now retains
immutable packed encoder/projection CPU weights while releasing per-call GPU
buffers. Keep this worker alive across jobs; prior experiment drivers stopped
workers and discarded their RAM state. Do not call this a disk/KV/video-state
cache or claim serial prewarm is parallel compute. Built-in CPU RAM streaming,
no LoRAs only. Existing CUDA block copy stream/events already overlap transfers
with queued compute; no new provider/synchronization architecture was introduced.

46 CPU tests passed. A corrected real safetensors tuple-path regression preceded
the GPU success: direct encoding bypassing caption LRU took33.272s cold,6.435s
for changed captions using retained weights,6.283s re-encoding originals; original
cold/warm outputs were bitwise equal. Retained footprint32,277,182,208bytes.
Evidence: local-records/prepared-weights-20261102. First cold preparation remains
necessary; report it separately and include it in full cold totals.

Current approved image is `je-refined-standing-reference-v2.png` and plan is
`all-ages-native-refined-standing-41-story-plan.json` in the reference workspace.
Preserve102-word FAQ, standing/planted feet, natural excited confident cadence,
smooth chest resonance with medium-high pitch,985frames/185chunk/25carry,
576x1024/24fps/seed42. Appearance changes retain slender thighs, rounded hips and
subtle abdominal definition. No extra speech/stretching or external TTS.
Timing driver: experiments/ltx-setup-20261102/refined-standing-41/run.py (workspace
root). It primes older captions once, times fresh changed captions and render,
and keeps the worker alive afterward. Deliver to Shared/Videos and open/play on
Mac immediately after completion, without delaying for extra media QA.

Refined standing41s completed and opened/played on Mac at
Shared/Videos/JE All Ages - Refined Standing - 41 Seconds.mp4. Render221.412s
(previous221.555s), fresh-caption prep6.493s, warm request including queue230.747s,
cold startup+prime+fresh prep+render272.352s (previous273.273s). Cold total did not
meaningfully improve; subsequent changed-caption preparation benefits from the
retained weights. Owner wait also included earlier debugging/GPU correctness
tests, not counted in render driver totals. Evidence local-records/refined-standing-41-20261102.
Persistent workerPID1996568 remains alive at that experiment's queue. Reuse it
for next jobs; stop explicitly before restoring RTX drafting. No extra ASR/decode
review was done before playback, and owner quality review remains pending.

## Owner's replacement FAQ wording and Fu Lu

Clean-ending41s render completed188.147s including preparation on the existing
warm worker, opened/played as Shared/Videos/JE All Ages - Clean Ending - 41 Seconds.mp4.
The owner explicitly said not to wait for the speech check. Respect immediate
review playback for subsequent media; do not add ASR/decode gates unasked.
After reviewing that video, the owner said everything else was perfect and
supplied a new exact76-word script. It is saved in
all-ages-native-owner-script-41-story-plan.json in the reference workspace.
This supersedes previous99/102-word dialogue. Keep the same approved reference,
voice direction, standing performance,41.04s,6x185/25carry,576x1024/24fps/seed42.
Emphasize ALL as a spoken word, not spelled letters. Do not rewrite the supplied
wording or add a recap. Current experiment: owner-script-41; media should be
Shared/Videos/JE All Ages - Updated Script.mp4 and opened/played on Mac promptly.

Separate dog task completed: female Chinese Crested Fu Lu, sourceIMG_4340.HEIC
in Shared/Images, converted to Fu Lu - Source.png with macOS
sips (original preserved). Native6.04s video greeting: Hello, My name is Fu Lu.
Shared/Videos/Fu Lu - Hello.mp4 opened/played on Mac. Submission32.595s including
5.708s prompt preparation. Same warm worker; no external TTS or image edit.
Evidence records: clean-ending-41-20261102 and fu-lu-hello-20261102.

Owner-script41s completed188.647s including6.298s fresh-caption preparation using
the warm worker. Opened/played on Mac: Shared/Videos/JE All Ages - Updated Script.mp4.
Exact prompt wording was checked; no ASR/decode gate was added. Do not claim
generated speech is word-perfect without owner review. Evidence:
local-records/owner-script-41-20261102. Worker1996568 stays alive at the same queue.

## Restored full opening after owner-script v2

The owner revised the FAQ body to all ages because counting through algebra,
success as young as2years old, and college algebra confidence; keep the existing
If your student ending and close: Do me a favor, go check it out okay?
V2 incorrectly removed the original hook/question. Owner corrected this: only
add this to the original opening, retaining Hey! Okay, check this out guys. I get
asked this ALL the time, what ages does Elephant Learning cover?
Owner also reported stuttering. ffmpeg decoded v2 without errors,985frames/24fps,
but this does not establish smooth perceptual speech/video. Whisper suggests
extra speech near the end and is not ground truth. Stutter modality remains
unconfirmed; owner said render restored opening first and decide afterward.

Current89-word exact script: all-ages-native-restored-opening-41-story-plan.json
in the reference workspace. Same approved reference,voice,41.04s,six185-frame
windows/25carry,seed42,576x1024/24fps. Keep young-student and college-algebra
sentences intact. Final long sentence splits after help them, with closing in
last caption. Experiment restored-opening-41 uses existing worker1996568; deliver
Shared/Videos/JE All Ages - Restored Opening.mp4 and open/play immediately.
No additional ASR/decode playback gate. Prior rejected v2 evidence:
local-records/owner-script-v2-41-20261102.

Restored-opening41s completed and opened/played on Mac at the path above without
additional media QA. Prompt preparation5.858s; exact driver timing and89-word
script in local-records/restored-opening-41-20261102. Do not claim stutter or
word-perfect speech fixed before owner reviews; requested outcome was preview
with opening restored. Same warm worker remains alive.

## Four-window FAQ trial

Owner reported drawn-out speech in windows3/4 and requested merging3+4 and5+6.
Current88-word script all-ages-native-four-windows-41-story-plan.json uses four
prompts: restored opening,all-ages explanation,combined young/college student
statement,full closing. Middle exact wording ends college algebra find confidence.
Use four265-frame windows/25carry to retain985frames/41.04s. Same reference,
voice,standing performance,seed42,576x1024/24fps. Unlike earlier six-window jobs,
time allocation is first11.04s then10s new body per window; owner review needed
for cadence. All sentences fit inside individual windows now.
Completed186.275s render including prep,187.635s submission total; opened/played
Shared/Videos/JE All Ages - Four Windows.mp4 directly on Mac. No ASR/decode gate
or quality approval implied. Evidence local-records/four-windows-41-20261102.
Worker1996568 remains alive with CPU weights and video models retained.

## Preferred output, second take and shared cleanup

Owner called first four-window JE close to perfect, noting funny audio on we cover
from counting through algebra. Requested a second take with same prompts and cleanup.
Take2 uses same input/settings but seed43 (first take42); all4 captions hit cached
embeddings in0.013s. Opened/played Shared/Videos/JE All Ages - Four Windows - Take 2.mp4.
Keep first JE All Ages - Four Windows.mp4 and Fu Lu - Hello.mp4. Eleven other
shared videos were explicitly authorized for deletion and removed, with stale
sidecars. Current visible videos are those three. No new audio-quality approval
or spoken-phrase correctness is implied for Take2 until owner reviews.

Current Images must keep BOTH JE - Refined Standing Reference v2.png AND Fu Lu -
Source.png. The latter was mistakenly included in an archive move, then immediately
restored on owner clarification; workspace alias repaired. Other images archived
at Shared/Archive/Images-20261102-214611 on the same RAID5, not destroyed. Original
IMG_4340.HEIC was already absent in cleanup listing, only its orphan sidecar present.
Evidence/timing/manifests local-records/four-windows-take2-20261102. Worker1996568
remains alive with retained models and weights.

## A/B edit with Google Drive B-roll

Owner requested editorial assembly: B base, B-roll at Really, return on have in
We have seen success (preserve B walking), and A's picture/audio for Do me a favor
closing. Original A/B/Fu Lu stay intact. The first edit mistakenly retained Really
and owner reported fast-forward appearance. Rebuilt from original sources,
removing B11.125–13.25s from picture/audio. Return sourceB21.5417s, cut to A38.25s
after B38.9583s; corrected length39.625s/951frames/24fps. No time scaling/tempo
filter. Explicit QuickTime playback1x was observed after reopening corrected file.
Do not claim the reported perceptual speed issue is resolved without owner review.

Current edited review: Shared/Videos/JE All Ages - Edited A+B.mp4 (replaced failed
export; failed file retained on scratch only). App-use B-roll from verified Drive
file1NvqtYBFnQ0inut33ER1EFhImCOHuiKsQ, Students Using Elephant Learning App.mp4,
two portrait crops from30s and300s. B-roll audio excluded; B voice under footage.
Drive plugin raw download failed413, rclone downloaded read-only. Marketing index
was read for discovery; no Drive write or upload. Full index and source media stay
outside Git. Repro scripts/timelines: local-records/je-ab-edit-20261102.
Shared Images must still keep JE reference AND Fu Lu - Source.png.

Owner then requested collapsing gap near17s, returning from B-roll on seen, and
cutting to A at If your student is working on for the entire remainder. Latest
review is Shared/Videos/JE All Ages - Final Cut.mp4,37s/888frames/24fps, opened and
played on Mac at observed1x. Earlier Edited A+B review was moved back to scratch.
New source timeline: B0:267; B-roll with B audio318:456 then508:522; B522:751;
A745:985. Really removal retained; B19–21.1667s gap removed, leaving short natural
pause. Return sourceB21.75s (seen), output17.4583s; switch to A source31.0417s,
output27s (If your student), through closing. Same portrait B-roll crops, shorter
second shot. No speed scaling. Evidence appended in local-records/je-ab-edit-20261102,
edit_tightened.py/tightened-timeline.json. A/B/Fu Lu sources and both Images keepers
remain intact. User creative review still pending; no ASR/decode playback gate.

Owner requested half-to-one-second pause on A side of If your student cut. A in
point moved745→732 (31.0417→30.5s), using its natural quiet lead-in before speech
at31.156s, about0.656s on A side. Adds13frames,901frames/37.5417s total. Other
cuts and speed unchanged. Opened/played at observed1x on Mac: Shared/Videos/JE All
Ages - Final Cut - Pause.mp4. Previous Final Cut moved back to scratch. Evidence
edit_paused.py/paused-timeline.json in same local-records folder. Owner review pending.

## Final approval, delivery, process guide and Fu Lu singing

Owner selected the pause edit as FINAL. Uploaded to existing Marketing/JE Google
Generated folder18jKdpIepMic7SNoD7sKdOJFdQBqltK1k as JE All Ages - Final.mp4,
DriveID1Q8fg73Sr6CBcOmxnfolpEU5D5uM7Zxq9. Size/checksum matched. Marketing CSV
ID1eTT7AHn4gL4zvFbAvx1NfzbhB2yrcvTf updated in place with one row;8771existing
rows preserved,8772after; prewrite concurrency hash and exact download readback
verified. Status owner_approved_finished,draft=false. No ad publication/scheduling.
Local shared filename now JE All Ages - Final.mp4; originalA/B preserved. Evidence:
local-records/je-final-delivery-20261102. Full index backups remain outside Git.

Owner explicitly requested a reusable guide for fresh threads: canonical helpers
marketing/JE-VIDEO-WORKFLOW.md plus complete examples/je-video prompts and A/B jobs,
linked from MARKETING-WORKER.md and this runner. Do not substitute this historical
log for that guide/current owner brief. Helpers had unrelated paper/INFRA changes;
only new marketing docs/examples were staged, with an isolated worktree used to
integrate newer remote commits without disturbing the dirty checkout.

Fu Lu limerick: five owner lyric lines, kissy guppy lips after guppy, crest toss
after flair; actions are silent directions. First19.708s recitation missed the
nose-in-air line (post-delivery transcript). Owner requested Michael Finnegan tune;
25.042s singing take included all lines in transcript but had unwanted music.
Owner clarified SOLO SINGING TO THE MELODY, no instruments/backing track. Latest
take: Shared/Videos/Fu Lu - Guppy Song - A Cappella.mp4,601frames,2x313windows,
25carry,seed44,25.042s; submission122.121s. Opened/played on Mac directly.
Prompts explicitly exclude instruments/beat/harmonies, but owner must assess audio
and melody; do not claim prompt compliance from generation success alone. Never
upload personal Fu Lu videos to marketing without instruction. Evidence under
local-records/fu-lu-{limerick,finnegan,acappella}-20261102; source photo preserved.

## November3 Fu Lu outdoor walking hook

New source JPEG in Shared/Images: AB87D244-0AE1-4916-9431-F7CC2BBCC06A_1_201_a.jpeg.
Owner requested walking dog with her two-syllable name taking a whistle-like
hip-hop hook. Assistant offered original generated hip-hop-style music; do not
describe it as using the referenced commercial recording. No song was downloaded
or sampled. Current brief explicitly requests music; prior no-backing constraint
was for the separate limerick, not a global restriction on all Fu Lu videos.
Built-in imagegen reframed the new photo into portrait full-body walking seed:
Shared/Images/Fu Lu - Walking Reference.png. Original photo/tool output preserved.
New native video Shared/Videos/Fu Lu - Walking Hook.mp4 opened/played on Mac.
217frames/24fps=9.0417s,one217-frame window,no carry,seed46,576x1024;
submission45.098s on existing worker1996568. Prompts request three two-note Fu Lu
vocal hooks over original instrumental; owner review of timing/music/identity
pending. Exact prompt and seed-image edit evidence:
local-records/fu-lu-walk-hook-20261103. Runtime queue still uses November2
refined-standing-41/queue; new driver explicitly points there rather than assuming
a same-date queue. No marketing upload or deletion of existing sources.

## Fu Lu rap extension and pending owner melody-loop selection

Owner requested extending approved Walking Hook with My name is Fu Lu, pronounced
with ooooh/looooh. Native dry rap was generated from original last frame216,
then edited onto intro with an actual source-audio loop; not latent-state resume.
V1 used opening two-beat crop0.336–1.456s and was rejected as jarring/incorrect.
Owner clarified pauses: My name is... Fu... Lu. Pronounced with an... Ooooh... loooh.
V2 generated249frames,seed48,10.375s with pauses requested. It used later audio
2.016–8.736s (6.72s),7-frame bridge,19.125s total. Opened/played Shared/Videos/Fu Lu -
Walking Rap v2.mp4 at observed1x; owner rejected loop again. Do not label either
loop correct or approved. Original Walking Hook remains intact. V1 shared rap
export was absent when v2 began; do not infer why or recreate it unasked.

Crucial clarification: owner wants the WHOLE MELODY over the beat, not drum-period
matching. Previous cuts were inferred from onset/tempo analysis and did not identify
the desired melodic phrase. This session cannot actually listen: forwarding audio
returned audio content omitted because you do not support audio input. Do not claim
to have heard/verified the melody, or treat Whisper's music transcription as truth.
Stop guessing boundaries. Owner loop selection is pending.

A local selector is open in Safari on Mac: Shared/Incoming/Fu Lu Loop Selector.html.
It plays the original9s Walking Hook, offers Mark start(I)/Mark end(O), draggable
boundaries, Loop selection, and Save selection JSON download. Owner can report the
two times or save fu-lu-loop-selection.json on Mac. Once supplied, use those exact
source bounds for the melodic loop and revise the existing v2 editorial mix.
No need to regenerate the rap just to change the audio loop. Repro scripts and
HTML saved in local-records/fu-lu-rap-{extension,v2}-20261103; media stays outside Git.

Owner supplied exact melody bounds3.959–8.5s, then corrected end to8.65s. Current
authoritative loop is3.959–8.650s of original Walking Hook (4.691s),225168samples
at48kHz. New mix restarts it at original endpoint8.65s, then13.341/18.032s, with
5ms de-click fades preserving full loop period; no tempo/beat-boundary guessing.
Reuses paused v2 rapper unchanged; same19.125s picture. Opened/played on Mac at1x:
Shared/Videos/Fu Lu - Walking Rap - Selected Loop.mp4. Owner audible-join review
pending. Evidence local-records/fu-lu-rap-selected-loop-20261103. Earlier pending
selection notes and guessed ranges are superseded. No model rerender needed.

Owner reported gap in3.959–8.65loop. Source silencedetect found0.248687s quiet at
its beginning; owner suggested earlier3.6start. Latest trial uses exact3.600–8.650s,
5.05s/242400samples at48kHz,5ms edge fades without period-shortening overlap.
Restarts8.65/13.7/18.75s. Rap/pauses/video unchanged,no model rerender. Opened/played
on Mac at1x: Shared/Videos/Fu Lu - Walking Rap - Loop 3.6.mp4,19.125s. Owner review
pending; do not assert auditory seamlessness. Evidence local-records/fu-lu-rap-loop-36-20261103.

Owner found3.6too early and requested3.75. Latest selected source is3.750–8.650s,
4.9s/235200samples at48kHz. Restarts8.65/13.55/18.45s. Paused rap/video unchanged,
19.125s. Opened/played on Mac1x: Fu Lu - Walking Rap - Loop 3.75.mp4. Owner review
pending; supersedes3.6trial. Repro local-records/fu-lu-rap-loop-375-20261103.

## Full Fu Lu rap, November3

Owner selected3.8–8.75s melody, then reported its repeating gap. The short approved
Blended Loop uses450ms qsin overlap to cover the quiet phrase head,4.5s effective
period. Owner called it awesome and approved the full rap lyrics plus spins.
Latest Shared/Videos/Fu Lu - Full Rap.mp4 is59.875s: preserved19.125s opening,
new985-frame native rap body,7-frame video bridge. Four265/25carry windows,seed49,
last approved frame458 as image seed. Warm submit187.643s,compose8.470s. Music
retains the approved overlap method; no tempo scaling or external TTS. Immediate
Mac review; do not claim exact spoken words, spins or quality verified by generation.
Evidence local-records/fu-lu-full-rap-20261103. Original sources preserved.

Owner requested Shared/Videos split into JE and FuLu; all matching media and
Apple sidecars moved into those folders,15 local workspace symlinks repaired.
Owner reported vocal overlap at full-rap extension join. Original7-frame video
bridge also overlapped native vocal tracks. Corrected clean join retains full
opening19.125s, holds last frame0.5s, then starts body at19.625s. Voice tracks
never overlap; continuous approved music preserved. Latest FuLu/Fu Lu - Full Rap -
Clean Join.mp4 is60.6667s/1456frames. No model rerender or tempo change.

## Shared testing preserves LTX / GLM mode

Owner explicitly requested CPU-heavy shared tests stop LTX as well as GLM and
restore the same prior mode. Helpers compute-control.js now saves live draft
status and exact LTX worker argv/env/cwd in the durable first-pause capture. It
lets the current scene finish, stops both for tests, and restores GLM + draft
state before LTX. Video returns with drafting OFF; conversation returns with
drafting ON and LTX OFF. No service previously OFF is enabled. RAM caches must
rebuild after restart. See helpers compute/README.md and RIPPER3-RUNNER.md.
Validation:137 lifecycle checks, including a real tiny CPU-only queue fixture;
owner's live LTX/GLM were only inspected, not stopped for this validation.
