Sunny Yard v3 — foreground occlusion correction

Owner reported JE walking in front while balls stayed painted over her.
Uses unchanged original LTX scenes and original ground-ball graphics.
Only ball-layer alpha is modified: JE silhouette masks balls and shadows.
Foreground uses source-color separation against green lawn, keeping components
connected to the left (the character), filling interiors, and a 0.5-pixel soft edge.
This is specific to this gray/pink character and green lawn; not a general
segmentation model for arbitrary scenes.

All3000frames processed.197frames have solid ball pixels occluded.
Every frame checked: protected foreground core has zero ball alpha;
unmasked ball pixels keep their original alpha.
Strongest crossing:24.21–24.75s, both balls hidden by the original JE silhouette.
Before/after samples also checked around54s and85.7–86.2s.
Original approved AAC soundtrack is packet-copied and hash-checked again.
No model rerender, voice generation, SFX or timing change.
The prior v2 is preserved for comparison.
