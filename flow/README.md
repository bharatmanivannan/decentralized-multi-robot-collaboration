# Flow

Ritwik. Updated 4 Dec 2026.

This folder is the work: dataset, model, simulator notes, and the eval. The scoreboard is in the root [README](../README.md). The order of what comes next is in [project_flow.md](../project_flow.md).

## Baseline

| Policy | Grasp | Place | Task complete | Gripper |
|---|---|---|---|---|
| Pretrained SmolVLA | 0/3 | 0/3 | 0/3 | about -10 to 0 deg |
| Random | 0/3 | 0/3 | 0/3 | wide swing, no grasp |
| Fine-tune, step 20,000 | 3/3 | 1/3 | 0/3 | 0 to 42 deg |

Headless, seed 1000, 60 seconds, three episodes. The step 2,000 and 10,000 runs also grasp 3/3 and finish 0/3. Script:

```bash
cd leisaac
python ../flow/04_rollout/eval_rollout.py \
    --policy pretrained \
    --episodes 3 --seed 1000 --episode_length_s 60 \
    --headless --enable_cameras --device cuda:0
```

`--policy random` does not need the policy server. SmolVLA does. Start `start_policy_server.py` first. The scored fine-tune clips are under [../videos/finetune](../videos/finetune).

Rows: [eval_metrics.csv](04_rollout/report/eval_metrics.csv), [finetune_metrics.csv](04_rollout/report/finetune_metrics.csv).
Clips: [../videos](../videos/README.md).

GR00T N1.6 uses its own server on port 5555 and `04_rollout/eval_groot_score.py`. The scene is `LeIsaac-SO101-PickOrange-v0`. Seed 1000, three episodes, 896 steps. Grasp is 3/3 at steps 2,000, 6,000, and 10,000. Place is 2/3, 0/3, and 2/3. Task completion is 0/3. Rows: [groot_metrics.csv](04_rollout/report/groot_metrics.csv). How those cells were counted is in [../groot.md](../groot.md).

```bash
cd leisaac
python ../flow/04_rollout/eval_groot_score.py \
    --checkpoint step10000 \
    --video_dir ../videos/finetune/groot_step10000 \
    --csv ../flow/04_rollout/report/groot_metrics.csv \
    --episodes 3 --seed 1000
```

The GR00T server has to be listening on port 5555 first, with `--use_sim_policy_wrapper`. The settings table under this section is the SmolVLA eval.

## Settings

| Setting | Value |
|---|---|
| Instruction | `Grab orange and place into plate` |
| Cameras | front → `camera1`, wrist → `camera2` |
| Joints | shoulder pan, shoulder lift, elbow flex, wrist flex, wrist roll, gripper |
| Horizon | 16 |
| Scene | `LeIsaac-SO101-PickOrange-Direct-v0` |
| Simulator | Isaac Sim 5.1.0 on the lab RTX 4090. Headless for scoring. |

## Dataset

```bash
python flow/01_dataset_exploration/explore_dataset.py
```

60 episodes, 36,293 frames, 30 fps, 480×640, six joint actions. Task string: `Grab orange and place into plate`.

![Episode 0, front camera, start / middle / end](01_dataset_exploration/report/ep000_front_start_mid_end.jpg)

*Start: three oranges on the table, arm at rest. Middle: one orange already in the plate. End: all three in the plate, arm back at rest.*

Full writeup: [dataset report](01_dataset_exploration/report/dataset_report.md).

## Model

```bash
python flow/02_model_exploration/contract_test.py
```

`lerobot/smolvla_base`, 450M parameters. One real frame goes in, six joint numbers come out, in our order. The numbers are close to zero. The demonstration on that frame is in the tens of degrees. That is the starting point.

Full writeup: [model report](02_model_exploration/report/contract_test_report.md).

## Older notes

`03_sim_setup/RUNBOOK.md` and `04_rollout/RUNBOOK.md` are the RunPod plan from October. I did not use that machine. The 4090 notes are in `Lab_log.md`.
