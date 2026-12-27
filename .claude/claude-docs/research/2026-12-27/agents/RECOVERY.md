---
reader: the main thread and later sessions; no knowledge of this session is assumed
shape: report
date: 2026-12-27
---
# Recovery of the text files deleted on 2026-12-27

All 20 text files that stood directly in `benchmarks/runs/2026-12-27/studio/agents/` and its `briefs/` folder are rebuilt, and no file stopped at an edit. That folder was deleted at about 15:21. Seven files are new here, six equal the copies that were already here, and seven differ and stand beside them as `<name>.replayed.md`.

I replayed each file's writes and edits in time order from the transcripts of session `1782d0b3-4419-4c20-b93e-a1d785f5d3de` and its agents. "Complete" means that every write found before the deletion was applied. A report whose builder was still working is therefore an unfinished draft, as it was on disk.

The check was the byte count. A folder listing at 15:18:06 shows all 15 files of the main folder, and a listing at 14:45:20 shows the 5 briefs. Every rebuilt file has the listed size at that time. Sizes agree; no checksum of the lost files exists.

| File here | Last written by | Bytes | State | Final size confirmed by a listing |
|---|---|---:|---|---|
| `briefs/b1_director.md`, new | the main session | 8,304 | complete, last write 14:52 | no listing after the last write |
| `briefs/b2b_first_cut.md`, new | the main session | 6,565 | complete, last write 14:37 | yes |
| `_followups.md`, new | the main session | 2,175 | complete, last write 15:04 | yes |
| `e_select_video.md`, new | agent `aa183a38e08c5dadc` | 28,884 | complete, last write 14:43 | yes |
| `e_compaction.md`, new | agent `ad12e86c280ed554a` | 8,268 | complete, last write 14:45 | yes |
| `briefs/b3a_marks_backend.md`, new | the main session | 8,612 | complete, last write 14:44 | yes |
| `briefs/b4_directed_any_pair.md`, new | the main session | 7,199 | complete, last write 14:44 | yes |
| `_shared_context.md`, equal to the copy already here | the main session | 4,761 | complete, last write 14:10 | yes |
| `_builders.md`, equal to the copy already here | the main session | 4,642 | complete, last write 14:31 | yes |
| `briefs/b2a_knowledge.md`, equal to the copy already here | the main session | 5,759 | complete, last write 14:36 | yes |
| `e_recipes_loops.md`, equal to the copy already here | agent `ae0974fe34b5f9a9e` | 42,172 | complete, last write 14:28 | yes |
| `e_seams.md`, equal to the copy already here | agent `a0d146767cb082178` | 37,894 | complete, last write 14:21 | yes |
| `e_recipes_pairs.md`, equal to the copy already here | agent `ac0fc37dc57be1452` | 44,851 | complete, last write 14:26 | yes |
| `e_f1_changes_chain.replayed.md`, beside the copy already here | agent `af0f87248ebf11ac1` | 16,241 | complete, last write 15:19 | no listing after the last write |
| `e_f2_editor_view.replayed.md`, beside the copy already here | agent `ab7b6f97105b0dbdf` | 1,898 | complete, last write 15:19 | no listing after the last write |
| `e_f3_timeline_model.replayed.md`, beside the copy already here | agent `a45b68fe2465a47f2` | 27,501 | complete, last write 15:15 | yes |
| `e_s1_file_dialog.replayed.md`, beside the copy already here | agent `a98ffee76a21594b8` | 10,173 | complete, last write 15:13 | yes |
| `e_b2a_knowledge.replayed.md`, beside the copy already here | agent `a38bca7388421c11f` | 16,091 | complete, last write 15:17 | yes |
| `e_b3a_marks_backend.replayed.md`, beside the copy already here | agent `aa1dded8ebc416302` | 7,939 | complete, last write 15:20 | no listing after the last write |
| `e_b4_directed_any_pair.replayed.md`, beside the copy already here | agent `aee8d3cfb1b68d73a` | 4,316 | complete, last write 15:04 | yes |

`briefs/b1_director.md` grew after the listing of the briefs: 664 bytes were appended at 14:46 and one time was corrected at 14:52. Its size before that is confirmed by the listing. At 14:51 an agent printed the whole file, and the text equals the rebuilt one except for that corrected time.

## Text that did not come from a transcript

- `e_compaction.md` holds a proof script and its output. Both came from the scratch folder `scratchpad/r17/`, where they still stood.
- `e_f3_timeline_model.replayed.md` holds the shortened real answers from `scratchpad/examples.md`, dated 15:10, the minute of the edit that read it.
- One row of `e_recipes_pairs.md` was computed from files on disk. I took the row that the command printed.

## How the seven replayed files differ from the copies here

The copies here were written after the deletion and are the later reports. I changed none of them. Builders may still be adding to four of them.

| Report | Difference |
|---|---|
| `e_f1_changes_chain` | The copy here has the state of the gates, the list of what ran from 15:05 to 15:22, and the scripts in full. The replayed one still has the placeholders `STATUS_LINE` and `TESTS_LINE`. |
| `e_f2_editor_view` | The replayed one is an early draft with most sections "to fill". The copy here is the full report. |
| `e_f3_timeline_model` | The copy here adds the lost folders and shortens some rules. The replayed one has the first wording and the placeholder `FINAL_RUN`. |
| `e_s1_file_dialog` | The replayed one is longer, with a table of files and the section "Tests and their mutations". It has the placeholder `GATES_LINE`; the copy here has the gate results. |
| `e_b2a_knowledge` | The copy here adds the gate results, the incident and what ran from 15:05 to 15:22. The replayed one has placeholders where line counts and gate results belong. |
| `e_b3a_marks_backend` | The replayed one holds "Contracts as built" and five sections "to fill". The copy here is the full report with its scripts. |
| `e_b4_directed_any_pair` | The replayed one describes the state at 15:10, without a result. The copy here is the full report. |

## What could not be rebuilt

- **Pictures and clips**: every screenshot, comparison picture, frame and render. The transcripts hold no files of these.
- **Jobs**: the job folders under `benchmarks/runs/2026-12-27/studio/`, with their plans, renders, picks and records. The transcripts name jobs of all four flows (loop, pair, director, align), including those of the night before.
- **Probe folders**: `e_recipes_loops/`, `e_recipes_pairs/`, `e_seams/`, `e_select/`, `e_s1_probe/`, `e_f1_changes_chain/`, `e_f2_probe/`, `e_f3_probe/`, `e_b2a_probe/`, `e_b3a_probe/` and `e_b4_probe/`. I did not try their scripts, which were outside this task. Many were written by a command, so their text can be replayed the same way.
- **The `watch/` folder**: its logs, and `summary.txt`. The main session printed the summary in parts, and its last lines read `studio_test rc=0 274s`, `studio_acceptance rc=0 629s`, `WATCH_DONE`.

`e_b1_director.md` and `e_b2b_first_cut.md` are named in the briefs, but no write of them exists before the deletion.

One edit each of `_builders.md`, `e_b2a_knowledge.md` and `e_b3a_marks_backend.md`, at 15:21, never ran, because the folder was already gone. The `_builders.md` edit would have added two rules: a scratch subfolder with each builder's own name, with real copies and no links into the repo; and formatter commands that name their files.


Added by the main thread at 18:05: the seven `*.replayed.md` drafts were removed before the commit. Each was an older state of a report whose later copy stands in this folder.
