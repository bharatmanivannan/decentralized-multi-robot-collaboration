# Videos

Ritwik. Updated 4 Dec 2026.

SmolVLA files have the front camera on the left and the wrist camera on the right. Seed 1000, three episodes, 60 seconds, headless. GR00T is a second table further down. Those files are one camera each, and the episodes are about 15 seconds.

| Policy | Grasp | Place | Task complete | Gripper | Clips |
|---|---|---|---|---|---|
| Pretrained SmolVLA | 0/3 | 0/3 | 0/3 | about -10 to 0 deg | [baseline/pretrained](baseline/pretrained) |
| Random | 0/3 | 0/3 | 0/3 | wide swing, no grasp | [baseline/random](baseline/random) |
| Fine-tune, step 2,000 | 3/3 | 0/3 | 0/3 | 0 to 57 deg | [finetune/step2000](finetune/step2000) |
| Fine-tune, step 10,000 | 3/3 | 0/3 | 0/3 | 0 to 52 deg | [finetune/step10000](finetune/step10000) |
| Fine-tune, step 20,000 | 3/3 | 1/3 | 0/3 | 0 to 42 deg | [finetune/step20000](finetune/step20000) |

Ground truth, what a finished pick looks like, is in [ground_truth](ground_truth). Episodes 0, 1, and 30 from the dataset.

The one place at step 20,000 did not stick. `oranges_in_plate` was still 0 when the episode timed out, so I do not call that a finished task. [Episode 1 of that run](finetune/step20000/seed1000_ep01.mp4) is the clip to watch.

Rows for SmolVLA are in `flow/04_rollout/report/eval_metrics.csv` and `flow/04_rollout/report/finetune_metrics.csv`.

GR00T N1.6, scored 4 Dec. The procedure and the per-episode rows are in [../groot.md](../groot.md). Front and wrist are separate files, from the same pass as the numbers. Seed 1000, three episodes, 896 steps, about 15 seconds. Rows are in `flow/04_rollout/report/groot_metrics.csv`.

| Checkpoint | Grasp | Place | Task complete | Gripper | Clips |
|---|---|---|---|---|---|
| 2,000 | 3/3 | 2/3 | 0/3 | -9 to 58 deg | [finetune/groot_step2000](finetune/groot_step2000) |
| 6,000 | 3/3 | 0/3 | 0/3 | 0 to 83 deg | [finetune/groot_step6000](finetune/groot_step6000) |
| 10,000 | 3/3 | 2/3 | 0/3 | -4 to 57 deg | [finetune/groot_step10000](finetune/groot_step10000) |

The clip I would play is [step 10,000, episode 2, front](finetune/groot_step10000/episode_2_front.mp4). Two oranges were in the plate at the end. The task was still open.
