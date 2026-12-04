# Project flow

Ritwik. Updated 3 Dec 2026.

The simulator is Dr. Wu's RTX 4090. Training stays on the HPC. Dated notes are in `Lab_log.md`.

## Done

1. Dataset check on the laptop. 60 episodes, 36,293 frames, 30 fps, six joints, front and wrist at 480×640.
2. Model check on the laptop. `lerobot/smolvla_base` loads, 450M parameters, and returns six numbers. Those numbers sit near zero. The demonstrations on that frame are in the tens of degrees.
3. Isaac Sim 5.1.0, Isaac Lab 0.47.2, LeIsaac 0.4.0 on the 4090. The kitchen scene loads.
4. Headless baseline, then the H100 fine-tune, then the same eval on three checkpoints. Seed 1000, 3 episodes, 60 seconds, horizon 16.

| Policy | Grasp | Place | Task complete | Gripper |
|---|---|---|---|---|
| Pretrained SmolVLA | 0/3 | 0/3 | 0/3 | about -10 to 0 deg |
| Random | 0/3 | 0/3 | 0/3 | wide swing, no grasp |
| Fine-tune, step 2,000 | 3/3 | 0/3 | 0/3 | 0 to 57 deg |
| Fine-tune, step 10,000 | 3/3 | 0/3 | 0/3 | 0 to 52 deg |
| Fine-tune, step 20,000 | 3/3 | 1/3 | 0/3 | 0 to 42 deg |

The training loss is in `training.md`. Step 20,000 ended at 0.022. Grasp is 3/3. The oranges still do not stay in the plate, so task completion is 0/3. Clips are under `videos/`. Rows are in `flow/04_rollout/report/eval_metrics.csv` and `flow/04_rollout/report/finetune_metrics.csv`.

5. GR00T N1.6 fine-tune on the college HPC, 10,000 steps, then headless clips on the 4090 for steps 2,000, 6,000, and 10,000. Logged loss at step 10,000 is 0.029. The clips are in `videos/finetune/groot_step*`. Grasp, place, and task completion were not recorded. The writeup is `groot.md`.

## Next

RL has not been started. GR00T still needs the same grasp, place, and task numbers as the SmolVLA table before the two policies can sit on one scoreboard.

## Settings

| Item | Value |
|---|---|
| Policy | `lerobot/smolvla_base` |
| Dataset | `LightwheelAI/leisaac-pick-orange` |
| Scene | `LeIsaac-SO101-PickOrange-Direct-v0` |
| Simulator | Isaac Sim 5.1.0, Isaac Lab 0.47.2, LeIsaac 0.4.0 |
| LeRobot | 0.4.2 |
| Sim machine | Lab RTX 4090, headless |
| Train machine | HPC H100 or A100 |
| Cameras | front → `camera1`, wrist → `camera2` |
| Instruction | `Grab orange and place into plate` |
| Horizon | 16 |
| Metric | grasp rate, place rate, task completion, gripper range |
