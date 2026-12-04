# Decentralized Multi-Robot Collaboration

CMPE 295A. Advisor: Dr. Wencen Wu.

One simulated SO-101 arm picking three oranges onto a plate. SmolVLA and GR00T N1.6 are both scored. Everything is simulation.

The lab RTX 4090 has the scene and both score tables. Training was on the college HPC. RL has not been started.

## Scores

### SmolVLA

Seed 1000. Three episodes. 60 seconds. Headless. Front camera on the left of each clip, wrist on the right.

Grasp means the gripper got onto an orange at some point. Place means the place check fired. Task complete means all three oranges are in the plate and the arm is back at rest. On the one place hit, the orange was not still in the plate when the timer ended.

| Policy | Grasp | Place | Task complete | Gripper |
|---|---|---|---|---|
| Pretrained SmolVLA | 0/3 | 0/3 | 0/3 | stuck around -10 to 0 deg |
| Random | 0/3 | 0/3 | 0/3 | swings wide, still no grasp |
| Fine-tune, step 2,000 | 3/3 | 0/3 | 0/3 | 0 to 57 deg |
| Fine-tune, step 10,000 | 3/3 | 0/3 | 0/3 | 0 to 52 deg |
| Fine-tune, step 20,000 | 3/3 | 1/3 | 0/3 | 0 to 42 deg |

Step 20,000 is the one I compare to the baseline. The gripper closes now, and every episode gets a grasp. It does not finish the task.

Rows: [baseline](flow/04_rollout/report/eval_metrics.csv), [fine-tune](flow/04_rollout/report/finetune_metrics.csv). Training loss is in [training.md](training.md). It went from 0.147 at step 100 to 0.022 at step 20,000. That loss is not the result. The table above is.

### GR00T N1.6

Same four checks. Seed 1000, three episodes, 896 steps, about 15 seconds, headless. Front and wrist are separate files. How the cells were counted, and why this clock is shorter, is in [groot.md](groot.md). Rows: [groot_metrics.csv](flow/04_rollout/report/groot_metrics.csv).

| Policy | Grasp | Place | Task complete | Gripper |
|---|---|---|---|---|
| GR00T, step 2,000 | 3/3 | 2/3 | 0/3 | -9 to 58 deg |
| GR00T, step 6,000 | 3/3 | 0/3 | 0/3 | 0 to 83 deg |
| GR00T, step 10,000 | 3/3 | 2/3 | 0/3 | -4 to 57 deg |

Step 2,000 and step 10,000 both place on 2 of 3 episodes. Step 6,000 grasps and does not place. None of them finish the task. At step 10,000, episode 2 ended with two oranges in the plate. [That clip](videos/finetune/groot_step10000/episode_2_front.mp4).

## Videos

SmolVLA clips have the front camera on the left and the wrist on the right. GR00T clips are one camera per file. [videos/README.md](videos/README.md).

| Folder | What |
|---|---|
| [videos/ground_truth/](videos/ground_truth) | Dataset demos. This is a finished pick. |
| [videos/baseline/pretrained/](videos/baseline/pretrained) | Untrained SmolVLA. |
| [videos/baseline/random/](videos/baseline/random) | Random joint targets. |
| [videos/finetune/step2000/](videos/finetune/step2000) | Early fine-tune. |
| [videos/finetune/step10000/](videos/finetune/step10000) | Middle fine-tune. |
| [videos/finetune/step20000/](videos/finetune/step20000) | The checkpoint in the score table. |

The clip I would play first is [step 20,000, episode 1](videos/finetune/step20000/seed1000_ep01.mp4).

GR00T clips are under `videos/finetune/groot_step2000`, `groot_step6000`, and `groot_step10000`. Front and wrist are separate files. The one I would play is [step 10,000, episode 2, front](videos/finetune/groot_step10000/episode_2_front.mp4).

## Flow

1. Dataset and model checks on the laptop. Done.
2. Isaac Sim on the RTX 4090. Kitchen scene loads. Done.
3. Headless baseline, pretrained and random, with video. Done. Both 0/3.
4. Smoke test on the H100, then the full fine-tune, 20,000 steps. Done.
5. Same eval on steps 2,000, 10,000, and 20,000. Done. Grasp goes from 0/3 to 3/3. Task completion stays 0/3.
6. GR00T N1.6 fine-tune, then the same grasp, place, and task checks on steps 2,000, 6,000, and 10,000. Grasp is 3/3. Task completion stays 0/3. Writeup: [groot.md](groot.md).
7. RL has not been started.

Detail is in [project_flow.md](project_flow.md). The working notes are in [flow/README.md](flow/README.md).

## Setup

| Piece | Choice |
|---|---|
| Policy | `lerobot/smolvla_base`, 450M |
| Dataset | `LightwheelAI/leisaac-pick-orange`, 60 episodes |
| Scene | `LeIsaac-SO101-PickOrange-Direct-v0` |
| Simulator | Isaac Sim 5.1.0, Isaac Lab 0.47.2, LeIsaac 0.4.0 |
| LeRobot | 0.4.2, on the 4090 and on the HPC |
| Machines | RTX 4090 for sim. H100 or A100 for training. |
| Instruction | `Grab orange and place into plate` |
| Cameras | front → `camera1`, wrist → `camera2` |
| Action | shoulder pan, shoulder lift, elbow flex, wrist flex, wrist roll, gripper |
