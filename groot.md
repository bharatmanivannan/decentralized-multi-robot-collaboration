# GR00T N1.6

Ritwik. 3 Dec 2026.

Same kitchen, same SO-101, same line: `Grab orange and place into plate`. This run is GR00T N1.6, fine-tuned from `nvidia/GR00T-N1.6-3B`. SmolVLA stays in [README.md](README.md) and [training.md](training.md). The branch with these clips is `feature/ngroot1.6`.

## What I trained

College HPC, one GPU, same scratch root as the SmolVLA job. Isaac stayed off the cluster. The run config is in the Hugging Face checkpoint, under `experiment_cfg/config.yaml`.

| Item | Value |
|---|---|
| Base | `nvidia/GR00T-N1.6-3B` |
| Dataset on scratch | `/scratch/cmpe295-wu/019151535/dmrc/groot/pick_orange` |
| Output | `/scratch/cmpe295-wu/019151535/dmrc/groot/run` |
| Steps | 10,000 |
| Batch | 8 |
| Learning rate | 1e-4, cosine, 5% warmup |
| Precision | bf16, DeepSpeed stage 2 |
| Save | every 2,000 steps |
| What moved | diffusion model and projector |
| What stayed frozen | the language model and the vision backbone |
| Embodiment tag | `NEW_EMBODIMENT` |
| Cameras | `front`, `wrist` |
| Action | 5 arm joints, relative, plus the gripper, absolute |
| Chunk | 16 |
| Instruction | `Grab orange and place into plate` |
| WandB project | `dmrc-groot` |

The logged loss at the three checkpoints I kept:

| Step | Loss |
|---|---|
| 2,000 | 0.064 |
| 6,000 | 0.062 |
| 10,000 | 0.029 |

That loss is how close the predicted action chunk is to the demonstrations. It is not a grasp rate.

## Where the weights are

Inference checkpoints only. No optimizer state. Public:

| Step | Repo |
|---|---|
| 2,000 | https://huggingface.co/redsky17/gr00t-n16-pick-orange-step2000 |
| 6,000 | https://huggingface.co/redsky17/gr00t-n16-pick-orange-step6000 |
| 10,000 | https://huggingface.co/redsky17/gr00t-n16-pick-orange |

Step 10,000 is the checkpoint I would play. [Episode 0, front](videos/finetune/groot_step10000/episode_0_front.mp4).

## What I scored on the 4090

Headless, cameras on, 3 Dec 2026. Three episodes per checkpoint. The client asks for 900 steps and applies actions in chunks of 16, so each episode is 896 steps. At the scene's 60 Hz step that is about 15 seconds, shorter than the SmolVLA 60-second eval. The client does not set a seed.

Front and wrist are separate mp4s. They are in the repo.

| Checkpoint | Clips |
|---|---|
| 2,000 | [videos/finetune/groot_step2000](videos/finetune/groot_step2000) |
| 6,000 | [videos/finetune/groot_step6000](videos/finetune/groot_step6000) |
| 10,000 | [videos/finetune/groot_step10000](videos/finetune/groot_step10000) |

All nine episodes finished and wrote video. The eval script does not record grasp, place, or task completion, so I do not have those rates. The clips are the evidence.

The PNG frames the mp4s were built from are still on the lab disk, under each `episode_*` folder. They are not in git.

## How the eval ran

This is not the SmolVLA path. `start_policy_server.py` and `flow/04_rollout/eval_rollout.py` do not load this checkpoint.

The GR00T checkout is `/home/cmpe/Isaac-GR00T`, tag `n1.6.1-release`, commit `5dc80c4`. It sits outside this repo. The client script ships inside each Hugging Face repo as `eval_groot_lab.py`.

Scene is `LeIsaac-SO101-PickOrange-v0`. SmolVLA used the Direct task, `LeIsaac-SO101-PickOrange-Direct-v0`.

Server, from the Isaac-GR00T checkout, with the `leisaac` Python:

```bash
python gr00t/eval/run_gr00t_server.py \
  --model_path $MODEL \
  --embodiment_tag NEW_EMBODIMENT \
  --port 5555 \
  --use_sim_policy_wrapper
```

`--use_sim_policy_wrapper` has to be there. The client sends flat observation keys.

Client, same Python, after the server answers a ping on port 5555:

```bash
GROOT_EVAL_DIR=/home/cmpe/Desktop/DMRC/videos/finetune/groot_step10000 \
  python $MODEL/eval_groot_lab.py
```

`GROOT_EVAL_EPISODES` defaults to 3. The client is headless and forces cameras on.

## What I did not do

- I did not compute grasp, place, or task completion for GR00T.
- I did not score the untouched `nvidia/GR00T-N1.6-3B` base. These three runs are the fine-tune.
- I did not run RL.
- I did not put a second arm in the scene.
- I did not commit the PNG frame dumps, `leisaac/`, `logs/`, or `models/`.
- The Isaac-GR00T tree is not part of this git repo.

## If asked

**Why a different eval script?** GR00T speaks its own server on port 5555. SmolVLA speaks LeRobot gRPC on port 8080. The observation keys are different too: GR00T wants `video.front`, `video.wrist`, `state.single_arm`, and `state.gripper`.

**Why is the scene name different?** The client that came with the checkpoint builds `LeIsaac-SO101-PickOrange-v0`. That is the manager task. The SmolVLA score used the Direct task.

**Why is 10,000 the one to watch?** It is the end of the run, and the logged loss is 0.029, down from 0.064 at step 2,000. The video still has to be watched. I do not have a grasp number to put next to the SmolVLA 3/3.

**Why are the clips shorter than SmolVLA?** The client is fixed at 900 steps, and 16-step chunks stop it at 896. SmolVLA was timed at 60 seconds.

**Why are front and wrist separate files?** The client writes one mp4 per camera. SmolVLA's eval stacks them side by side.
