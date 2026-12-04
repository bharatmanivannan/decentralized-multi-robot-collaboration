# GR00T N1.6

Ritwik. Updated 4 Dec 2026.

This is the second policy on the same pick-orange task. One simulated SO-101, three oranges, one plate, the line `Grab orange and place into plate`. I fine-tuned `nvidia/GR00T-N1.6-3B` and scored it on the lab RTX 4090. SmolVLA is in [README.md](README.md) and [training.md](training.md). The branch with this writeup and the clips is `feature/ngroot1.6`. The name is missing the g. That is the branch.

I wanted a second imitation-learning policy next to SmolVLA before spending time on RL. The comparison only works if both policies are scored with the same four numbers: grasp, place, task completion, and how far the gripper moved. Training loss says how close the network is to the demonstrations. The grasp rate comes from the 4090.

## What I trained

College HPC, one GPU, same scratch account as the SmolVLA job. Isaac stayed off the cluster. The H100 and A100 have no RT cores, so they cannot render the Isaac cameras. Training is a dataset and a GPU. Scoring is the 4090.

The run config is saved inside the Hugging Face checkpoint, at `experiment_cfg/config.yaml`.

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

I kept three checkpoints so the clips can show an early policy, a middle one, and the end of the run.

| Step | Loss |
|---|---|
| 2,000 | 0.064 |
| 6,000 | 0.062 |
| 10,000 | 0.029 |

Step 10,000 is the end of training. Its loss is the lowest. On the score table it ties step 2,000. Step 6,000 sits between them on the loss curve and places nothing. That is why the loss table and the score table both have to be in the writeup.

## Where the weights are

Inference checkpoints only. The optimizer state stayed off Hugging Face. The repos are public.

| Step | Repo |
|---|---|
| 2,000 | https://huggingface.co/redsky17/gr00t-n16-pick-orange-step2000 |
| 6,000 | https://huggingface.co/redsky17/gr00t-n16-pick-orange-step6000 |
| 10,000 | https://huggingface.co/redsky17/gr00t-n16-pick-orange |

## What the four numbers mean

I used the same LeIsaac checks as the SmolVLA eval in `flow/04_rollout/eval_rollout.py`. An episode contributes 1 or 0 to each rate. The table cell is the count out of 3.

**Grasp.** At any step, the end effector is within 5 cm of an orange and the gripper joint is below 0.60 rad. Any of the three oranges counts. Once it happens, the episode stays a grasp even if the orange is dropped later.

**Place.** Either LeIsaac's `put_orange_to_plate` fires at any step, or at the end an orange's XY is still inside 10 cm of the plate. The place check itself wants the orange in that window, the end effector within 5 cm of it, and the gripper open (joint above 0.60 rad). The end-of-episode count is only the XY window. On this run, every episode I marked as a place still had one or two oranges in that window when the timer ended.

**Task complete.** LeIsaac's `task_done`. All three oranges are inside the 10 cm XY window, within 7 cm of the plate's height, and the arm is back at its rest pose. The scene's success termination uses that same check. I also count the episode if that termination fires. None of the nine episodes did.

**Gripper.** The sim joint named `gripper`, converted from radians to degrees. I record the min and the max over the episode. The cell in the summary table is the lowest min and the highest max across the three episodes, rounded to the nearest degree. The exact per-episode numbers are in the csv.

A place is an orange getting into the plate window. A finished task is all three oranges in the plate and the arm back at rest. I keep those separate on purpose. SmolVLA step 20,000 had one place that was gone by the timeout, so that row is place 1/3 and task 0/3. GR00T's place hits were still in the window at the end, and the task is still 0/3 because three oranges and a rested arm never happened together.

## How I got the table

There were two passes on the 4090.

On 3 Dec I ran `eval_groot_lab.py` from the Hugging Face repo. That script steps the scene and writes a front mp4 and a wrist mp4. It throws away the success flags from `env.step`, and it never calls the grasp, place, or task checks. The clips existed. The rates did not. That is the whole reason the first version of this file had folders and no score table.

On 4 Dec I wrote `flow/04_rollout/eval_groot_score.py` and ran it again. It keeps the same server, the same scene, the same instruction, the same 16-step chunks, and the same 896-step budget. Each step it calls the four checks above and appends one row to `flow/04_rollout/report/groot_metrics.csv`. I set seed 1000, the same seed as the SmolVLA table. I re-recorded the mp4s in the same pass, so the file in the repo is the episode the row describes. The old 3 Dec clips are gone. PNG folders under `episode_*` are leftovers from that first night. They are not the frames of these mp4s, and they are not in git.

The summary table is those nine rows, counted.

| Checkpoint | Grasp | Place | Task complete | Gripper | Clips |
|---|---|---|---|---|---|
| 2,000 | 3/3 | 2/3 | 0/3 | -9 to 58 deg | [videos/finetune/groot_step2000](videos/finetune/groot_step2000) |
| 6,000 | 3/3 | 0/3 | 0/3 | 0 to 83 deg | [videos/finetune/groot_step6000](videos/finetune/groot_step6000) |
| 10,000 | 3/3 | 2/3 | 0/3 | -4 to 57 deg | [videos/finetune/groot_step10000](videos/finetune/groot_step10000) |

Per episode, from the csv. `in_plate` is how many oranges were inside the 10 cm window at the last step.

| Checkpoint | Episode | Grasp | Place | In plate at the end | Task | Gripper (deg) |
|---|---|---|---|---|---|---|
| 2,000 | 0 | 1 | 1 | 2 | 0 | -3.48 to 51.99 |
| 2,000 | 1 | 1 | 1 | 1 | 0 | -9.35 to 55.54 |
| 2,000 | 2 | 1 | 0 | 0 | 0 | 0.00 to 58.23 |
| 6,000 | 0 | 1 | 0 | 0 | 0 | 0.00 to 83.16 |
| 6,000 | 1 | 1 | 0 | 0 | 0 | 0.00 to 51.15 |
| 6,000 | 2 | 1 | 0 | 0 | 0 | 0.00 to 45.70 |
| 10,000 | 0 | 1 | 0 | 0 | 0 | -3.54 to 56.59 |
| 10,000 | 1 | 1 | 1 | 1 | 0 | 0.00 to 37.81 |
| 10,000 | 2 | 1 | 1 | 2 | 0 | 0.00 to 41.94 |

Every episode grasped. Step 2,000 placed on episodes 0 and 1. Step 10,000 placed on episodes 1 and 2. Step 6,000 grasped, opened the gripper as wide as 83 degrees, and never left an orange in the window. All nine episodes ran the full 896 steps. The csv says `time_out` for that. I had turned the scene's own timeout off, so the word means "the step budget ended and `task_done` was still false."

The clip I would play is [step 10,000, episode 2, front](videos/finetune/groot_step10000/episode_2_front.mp4). Two oranges were in the plate window at the end. Step 2,000 episode 0 is the other episode that ended with two oranges in the window.

SmolVLA's best row, step 20,000, is grasp 3/3, place 1/3, task 0/3, on a 60-second episode. These GR00T rows are about 15 seconds. I am not calling GR00T the better policy off that difference.

## The procedure

Two processes. The server holds the checkpoint. The client is Isaac. I ran one checkpoint at a time so the 4090 was only loading one 3B model plus the simulator.

The GR00T code is `/home/cmpe/Isaac-GR00T`, tag `n1.6.1-release`, commit `5dc80c4`. It sits outside this repo. The Python is the `leisaac` conda env. That env has Isaac Sim 5.1, Isaac Lab 0.47.2, LeIsaac 0.4.0, and the GR00T package installed from that checkout.

I could not reuse `start_policy_server.py` or `eval_rollout.py`. Those speak LeRobot gRPC on port 8080, and they expect SmolVLA's camera names `camera1` and `camera2`. GR00T listens on port 5555 and wants `video.front`, `video.wrist`, `state.single_arm`, `state.gripper`, and `annotation.human.task_description`.

Server, from the Isaac-GR00T checkout:

```bash
python gr00t/eval/run_gr00t_server.py \
  --model_path $MODEL \
  --embodiment_tag NEW_EMBODIMENT \
  --port 5555 \
  --use_sim_policy_wrapper
```

`--use_sim_policy_wrapper` has to be there. The client sends flat keys, and the wrapper is what accepts them. I wait until the server answers a ping before starting Isaac.

Client, from the `leisaac` directory:

```bash
python ../flow/04_rollout/eval_groot_score.py \
  --checkpoint step10000 \
  --video_dir /home/cmpe/Desktop/DMRC/videos/finetune/groot_step10000 \
  --csv /home/cmpe/Desktop/DMRC/flow/04_rollout/report/groot_metrics.csv \
  --episodes 3 --seed 1000
```

Swap `--checkpoint` and `--video_dir` for step 2000 and step 6000, and point `--model_path` at that checkpoint. The client is headless and turns cameras on. The policy needs the images, so headless still renders. There is no live window.

Inside one episode the client does this:

1. Reset `LeIsaac-SO101-PickOrange-v0`. Seed 1000 is on the env config, so the small pose jitter of the oranges, the plate, and the front camera comes from that seed. Each new episode is another reset, so the three episodes are three draws, the same way the SmolVLA eval works.
2. Read `front` and `wrist`, plus the six joint positions. Convert the joints with `convert_leisaac_action_to_lerobot` and split them into five arm joints and one gripper. Isaac stores radians. That helper is the degree convention the policy was trained with.
3. Send those observations with the instruction string. Read back a chunk of 16 actions. The arm part is relative, the gripper part is absolute. Convert the chunk back with `convert_lerobot_action_to_leisaac` and step the sim one action at a time.
4. After every step, update grasp, place, and the gripper min/max. Every third step, append a frame to the front mp4 and the wrist mp4.
5. Stop early if the success termination fires. Otherwise stop at 896 steps. 900 divided by the chunk of 16 is 56 chunks, and 56 times 16 is 896. At 60 Hz that is about 15 seconds.
6. Count oranges still in the plate window, check `task_done`, and append the csv row.

The scene name is the manager task, `LeIsaac-SO101-PickOrange-v0`. SmolVLA's score used the Direct task, `LeIsaac-SO101-PickOrange-Direct-v0`. Same kitchen and the same checks. I left GR00T on the manager task because that is the scene named in the checkpoint and the scene the first client built. I have not rerun these weights on the Direct task.

## What I left out

- The untouched base `nvidia/GR00T-N1.6-3B`, with no fine-tune. The three rows are the fine-tune only. SmolVLA has a pretrained row. GR00T does not, yet.
- A 60-second GR00T episode. I kept the 896-step budget the client was written with. A longer episode could place more, or drop what it placed. I do not have that number.
- RL.
- A second arm.
- The PNG dumps, `leisaac/`, `logs/`, `models/`, and the Isaac-GR00T checkout. Those stay off this git repo.

## If asked

**Why a different eval script?** The servers speak different protocols. Port 5555 against port 8080, and different observation keys. The checks inside the episode are the same functions.

**Why is the episode shorter than SmolVLA?** The GR00T client steps 896 times. SmolVLA was timed at 60 seconds. I labeled both clocks on the scoreboard so the 2/3 place rate is read as a 15-second result.

**Why did 3 Dec have clips and no table?** The client that shipped with the checkpoint only saved video. I added the checks on 4 Dec and reran. The mp4s in the repo are the rerun.

**Why score step 6,000 if its loss barely moved from step 2,000?** So the middle of the run is on the table. The loss went from 0.064 to 0.062, and the place rate went from 2/3 to 0/3. The curve alone would have hidden that.

**Why is step 10,000 the clip?** It is the end of training, loss 0.029, and episode 2 ended with two oranges in the plate. The rate still ties step 2,000: grasp 3/3, place 2/3, task 0/3.

**Why are front and wrist separate files?** The client writes one mp4 per camera. SmolVLA's eval stacks them side by side, front on the left.
