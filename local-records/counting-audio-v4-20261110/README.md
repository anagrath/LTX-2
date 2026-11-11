# Counting audio v4 — internal QA then owner listening

Only counting was processed. Shapes/comparison and all video remain on hold.
The owner rejected prior outputs for skipped/changed words and rushed English.
Several fresh whole-ACE candidates remained unreliable; none was published.
The delivered candidate reconstructs narration cadence from the complete original
seed87 ACE performance, using pitch/formant-preserving whole-sentence retiming and
two-second sentence pauses. No separately generated speech was inserted. The song
PCM is copied unchanged and verified sample-for-sample. This is an editorial audio
rebuild, not a claim that the fresh generation experiments passed.

Final Shared/Audio/Music: Baby JE - Counting to Five - Audio Review v4.wav/.m4a.
Duration146.309833s. Complete opening and goodbye recovered verbatim by independent
Whisper Large v3 (cached on Mac) and CPU Granite5.0. The whole source transcript
matches the supplied song lyrics except one duplicate-five recognition artifact;
a focused102–107.4s source check recovers the correct line without the extra word.
Source/edited narration boundaries were checked against low-energy audio gaps;
use owner-confirmed5.208333s after How many, not raw ASR word endpoints. A trial
inserting gaps at ASR word boundaries split syllables and was rejected, preserved
in the scratch word-gap-trial directory. Preserve whole utterances for pacing.

Both exported formats decode completely; AAC is a review copy, WAV the master.
This session cannot listen to audio: the checks establish recognized wording,
retained song samples and controlled timing, not subjective naturalness or voice
approval. Owner must listen and explicitly approve this audio before video.
Do not batch other episodes or run legacy generate-all/prepare-review scripts.
All source and trial evidence remains in the scratch project referenced by JSON.
No Drive upload or external publication. No LTX generation was started.
