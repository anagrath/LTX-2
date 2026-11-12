Counting video v4 — scene changes between quantities, complete foreground masking

Owner reported v3 mask dropping before JE cleared the balls and suggested
scene changes between counts. Found the concrete defect: only foreground
components connected to the crop left edge were kept. At24.8–25.2s JE
was entirely inside the crop, so her body was incorrectly discarded.
New matte retains foreground components throughout the crop and at all edges.
Continuous48-frame24–26s regression is saved in crossing-regression.json.

New picture structure (hard cuts, original continuous audio):
0–10s original welcome;10–21.5s one on the path;21.5–36.4167s two by the slide;
36.4167–59.9583s three beneath the tree, including same-three spreading;
59.9583–72.875s four by the garden;72.875–90s five on the open lawn;
90–125s original final chorus and goodbye.

Five fresh LTX quantity shots use short wide lateral action. The one/two/four/
five shots each use a single generation window to avoid carry resets inside
those verses. The longer three/spreading shot stays in one setting across
two windows. Original welcome, chorus and outro footage are preserved.

New reference images were generated with built-in imagegen from the approved
JE yard reference. Exact prompts are in reference-prompts.json and paths in
references.json; all final images are saved under Shared/Videos/JE/YouTube/References.
No new board, labels, numerals, captions or SFX. Counting graphics stay exact.
Final125-second audio is the original approved AAC, packet-copied and checked.
