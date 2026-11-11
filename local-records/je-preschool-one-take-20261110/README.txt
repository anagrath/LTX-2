Three complete one-take preschool episodes — ready for owner review.

One continuous complete ACE performance per episode; no separately generated dialogue or song segments; no tempo changes. LTX audio frozen and source waveform retained. All educational diagrams and labels are deterministic post-production overlays.

Counting to Five
Duration: 131.542s
Landscape: /mnt/mongo-raid/shared/Videos/JE/Baby JE - Counting to Five - One Take - Landscape.mp4
Portrait: /mnt/mongo-raid/shared/Videos/JE/Baby JE - Counting to Five - One Take - Portrait.mp4
Whole ACE master: /mnt/mongo-raid/shared/Audio/Music/Baby JE - Counting to Five - One Take.wav

Name the Shapes
Duration: 131.542s
Landscape: /mnt/mongo-raid/shared/Videos/JE/Baby JE - Name the Shapes - One Take - Landscape.mp4
Portrait: /mnt/mongo-raid/shared/Videos/JE/Baby JE - Name the Shapes - One Take - Portrait.mp4
Whole ACE master: /mnt/mongo-raid/shared/Audio/Music/Baby JE - Name the Shapes - One Take.wav

More and Fewer
Duration: 146.542s
Landscape: /mnt/mongo-raid/shared/Videos/JE/Baby JE - More and Fewer - One Take - Landscape.mp4
Portrait: /mnt/mongo-raid/shared/Videos/JE/Baby JE - More and Fewer - One Take - Portrait.mp4
Whole ACE master: /mnt/mongo-raid/shared/Audio/Music/Baby JE - More and Fewer - One Take.wav

Verification: Bookend and focused source ASR; independent CPU Granite5 on disputed counting phrase; actual sampled raw/final visual inspection; H264/AAC geometry/framecounts; ten-second audio correlation against entire ACE source including bookends (>0.996 for both finished formats). Not human auditory approval.

Cleanup: 78 superseded/redundant media files; 772209856 bytes removed. Selected raw animations, scripts, settings, source hashes, curriculum evidence and protected references remain. Selected ACE UUID paths now symlink to the identical shared WAV master rather than storing a duplicate.

Counting take1 was rejected before animation because two recognizers reported an extra number in its two-ball verse. Selected take2 uses seed87 and explicit We stop at two. Rejected prompt/checks/hash retained, rejected WAV removed.

Reproducibility: /home/anagrath/ai/outputs/ltx/je-preschool-one-take-20261110
To reproduce audio: node ~/ai/code/ACE-Step-1.5/music.cjs generate /absolute/episode/audio-job.json (use a new output_dir). Each job contains the whole introduction, seven song sections, goodbye and shared reference_audio. Then select video mode and submit render-job.json using ripper3_ltx_worker.py. Regenerate timings for any changed waveform. compose.py adds exact graphics; export.py adds the held ending and portrait layout. Composed intermediates were removed after verification; rerun compose.py to rebuild them.
