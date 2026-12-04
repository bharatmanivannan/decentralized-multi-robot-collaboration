#!/usr/bin/env python3
"""Headless GR00T pick-orange eval with the same scores as the SmolVLA runs.

The GR00T server must already be listening on port 5555, started with
--use_sim_policy_wrapper. This client does not talk to start_policy_server.py.

Grasp, place, and task completion use LeIsaac's own checks. Gripper range is
the gripper joint, radians converted to degrees, min and max over the episode.
"""

import multiprocessing

if multiprocessing.get_start_method() != "spawn":
    multiprocessing.set_start_method("spawn", force=True)

import argparse
from pathlib import Path

from isaaclab.app import AppLauncher

parser = argparse.ArgumentParser(description="Score a GR00T N1.6 pick-orange checkpoint.")
parser.add_argument("--checkpoint", required=True, help="Short name written into the csv, such as step10000.")
parser.add_argument("--episodes", type=int, default=3)
parser.add_argument("--seed", type=int, default=1000)
parser.add_argument("--steps", type=int, default=900)
parser.add_argument("--horizon", type=int, default=16)
parser.add_argument("--instruction", default="Grab orange and place into plate")
parser.add_argument("--video_dir", required=True)
parser.add_argument("--csv", default="../flow/04_rollout/report/groot_metrics.csv")
parser.add_argument("--record_every", type=int, default=3)
parser.add_argument("--port", type=int, default=5555)
AppLauncher.add_app_launcher_args(parser)
args_cli = parser.parse_args()
args_cli.headless = True
args_cli.enable_cameras = True
if args_cli.device is None:
    args_cli.device = "cuda"

app_launcher = AppLauncher(vars(args_cli))
simulation_app = app_launcher.app

import csv

import cv2
import gymnasium as gym
import numpy as np
import torch
from isaaclab.managers import SceneEntityCfg
from isaaclab_tasks.utils import parse_env_cfg
from leisaac.tasks.pick_orange import mdp
from leisaac.utils.env_utils import dynamic_reset_gripper_effort_limit_sim, get_task_type
from leisaac.utils.robot_utils import convert_leisaac_action_to_lerobot, convert_lerobot_action_to_leisaac

import leisaac  # noqa: F401
from gr00t.policy.server_client import PolicyClient

ORANGES = ["Orange001", "Orange002", "Orange003"]
TASK = "LeIsaac-SO101-PickOrange-v0"


def gripper_index(env):
    names = list(env.scene["robot"].data.joint_names)
    for i, name in enumerate(names):
        if "gripper" in name:
            return i
    return len(names) - 1


def any_grasped(env):
    for name in ORANGES:
        if bool(mdp.orange_grasped(env, object_cfg=SceneEntityCfg(name))[0].item()):
            return True
    return False


def any_placed(env):
    for name in ORANGES:
        if bool(
            mdp.put_orange_to_plate(
                env, object_cfg=SceneEntityCfg(name), plate_cfg=SceneEntityCfg("Plate")
            )[0].item()
        ):
            return True
    return False


def oranges_in_plate(env):
    plate = env.scene["Plate"]
    plate_x = plate.data.root_pos_w[:, 0] - env.scene.env_origins[:, 0]
    plate_y = plate.data.root_pos_w[:, 1] - env.scene.env_origins[:, 1]
    count = 0
    for name in ORANGES:
        orange = env.scene[name]
        x = orange.data.root_pos_w[:, 0] - env.scene.env_origins[:, 0]
        y = orange.data.root_pos_w[:, 1] - env.scene.env_origins[:, 1]
        inside = (x < plate_x + 0.10) & (x > plate_x - 0.10) & (y < plate_y + 0.10) & (y > plate_y - 0.10)
        count += int(bool(inside[0].item()))
    return count


def task_complete(env):
    return bool(
        mdp.task_done(
            env,
            oranges_cfg=[SceneEntityCfg(name) for name in ORANGES],
            plate_cfg=SceneEntityCfg("Plate"),
        )[0].item()
    )


def as_uint8_hwc(image):
    if torch.is_tensor(image):
        image = image.detach().cpu().numpy()
    image = np.squeeze(image)
    if image.ndim == 3 and image.shape[0] in (3, 4) and image.shape[-1] not in (3, 4):
        image = np.transpose(image, (1, 2, 0))
    if image.shape[-1] == 4:
        image = image[..., :3]
    if image.dtype != np.uint8:
        scale = 255.0 if float(np.max(image)) <= 1.0 else 1.0
        image = np.clip(image * scale, 0, 255).astype(np.uint8)
    return np.ascontiguousarray(image)


def open_writer(path, frame):
    path.parent.mkdir(parents=True, exist_ok=True)
    height, width = frame.shape[:2]
    writer = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"mp4v"), 20.0, (width, height))
    if not writer.isOpened():
        raise RuntimeError(f"could not open video writer for {path}")
    return writer


def append_csv(path, row):
    path.parent.mkdir(parents=True, exist_ok=True)
    write_header = not path.exists()
    with path.open("a", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(row.keys()))
        if write_header:
            writer.writeheader()
        writer.writerow(row)


def main():
    env_cfg = parse_env_cfg(TASK, device=args_cli.device, num_envs=1)
    task_type = get_task_type(TASK)
    env_cfg.use_teleop_device(task_type)
    env_cfg.seed = args_cli.seed
    if hasattr(env_cfg.terminations, "time_out"):
        env_cfg.terminations.time_out = None
    env_cfg.recorders = None
    env = gym.make(TASK, cfg=env_cfg).unwrapped

    client = PolicyClient(host="localhost", port=args_cli.port, timeout_ms=15000, strict=False)
    if not client.ping():
        raise RuntimeError(f"GR00T server is not reachable on localhost:{args_cli.port}")

    grip_idx = gripper_index(env)
    video_dir = Path(args_cli.video_dir)
    csv_path = Path(args_cli.csv)
    target_steps = (args_cli.steps // args_cli.horizon) * args_cli.horizon
    print(f"[score] checkpoint={args_cli.checkpoint} seed={args_cli.seed} steps={target_steps}", flush=True)
    print(f"[score] gripper joint: {env.scene['robot'].data.joint_names[grip_idx]}", flush=True)

    for episode in range(args_cli.episodes):
        obs_dict, _ = env.reset()
        grasped = False
        placed = False
        grip_min = float("inf")
        grip_max = float("-inf")
        steps = 0
        done = False
        front_path = video_dir / f"episode_{episode}_front.mp4"
        wrist_path = video_dir / f"episode_{episode}_wrist.mp4"
        front_writer = None
        wrist_writer = None
        print(f"[score] episode {episode}", flush=True)

        def update():
            nonlocal grasped, placed, grip_min, grip_max
            grip = float(env.scene["robot"].data.joint_pos[0, grip_idx].item()) * 180.0 / np.pi
            grip_min = min(grip_min, grip)
            grip_max = max(grip_max, grip)
            grasped = grasped or any_grasped(env)
            placed = placed or any_placed(env)

        def record(policy_obs):
            nonlocal front_writer, wrist_writer
            if steps % args_cli.record_every != 0:
                return
            front = as_uint8_hwc(policy_obs["front"])
            wrist = as_uint8_hwc(policy_obs["wrist"])
            if front_writer is None:
                front_writer = open_writer(front_path, front)
                wrist_writer = open_writer(wrist_path, wrist)
            front_writer.write(cv2.cvtColor(front, cv2.COLOR_RGB2BGR))
            wrist_writer.write(cv2.cvtColor(wrist, cv2.COLOR_RGB2BGR))

        update()
        while simulation_app.is_running() and steps < target_steps and not done:
            obs = obs_dict["policy"]
            gr00t_obs = {}
            for key in ("front", "wrist"):
                img_data = obs[key].cpu().numpy()
                if img_data.dtype != np.uint8:
                    img_data = (img_data * 255).clip(0, 255).astype(np.uint8)
                gr00t_obs[f"video.{key}"] = img_data[:, None, :, :, :]
            joint_pos = convert_leisaac_action_to_lerobot(obs["joint_pos"])
            gr00t_obs["state.single_arm"] = joint_pos[:, None, 0:5].astype(np.float32)
            gr00t_obs["state.gripper"] = joint_pos[:, None, 5:6].astype(np.float32)
            gr00t_obs["annotation.human.task_description"] = [args_cli.instruction]

            action_dict, _info = client._get_action(gr00t_obs)
            arm_action = np.array(action_dict["action.single_arm"])
            grip_action = np.array(action_dict["action.gripper"])
            if grip_action.ndim < arm_action.ndim:
                grip_action = grip_action[..., None]
            action_horizon = np.concatenate([arm_action, grip_action], axis=-1)[0]
            action_horizon = convert_lerobot_action_to_leisaac(action_horizon)
            actions = torch.from_numpy(action_horizon).to(env.device)

            for i in range(min(args_cli.horizon, actions.shape[0])):
                if steps >= target_steps or done:
                    break
                action = actions[i].unsqueeze(0)
                dynamic_reset_gripper_effort_limit_sim(env, task_type)
                obs_dict, _, terminated, _, _ = env.step(action)
                steps += 1
                update()
                record(obs_dict["policy"])
                if steps % 120 == 0:
                    print(f"  step {steps}/{target_steps} grasped={int(grasped)} placed={int(placed)}", flush=True)
                if bool(terminated[0].item()):
                    done = True
                    break

        if front_writer is not None:
            front_writer.release()
            wrist_writer.release()

        in_plate = oranges_in_plate(env)
        complete = task_complete(env) or done
        row = {
            "policy": "gr00t_n16",
            "checkpoint": args_cli.checkpoint,
            "episode": episode,
            "seed": args_cli.seed,
            "grasped": int(grasped),
            "placed": int(placed or in_plate > 0),
            "oranges_in_plate": in_plate,
            "task_complete": int(complete),
            "gripper_min_deg": round(grip_min, 2),
            "gripper_max_deg": round(grip_max, 2),
            "steps": steps,
            "termination": "success" if complete else "time_out",
            "video": str(front_path),
        }
        append_csv(csv_path, row)
        print(
            f"[score] episode {episode} grasped={row['grasped']} placed={row['placed']} "
            f"in_plate={in_plate} task={row['task_complete']} "
            f"gripper={row['gripper_min_deg']}..{row['gripper_max_deg']} steps={steps}",
            flush=True,
        )

    env.close()
    simulation_app.close()


if __name__ == "__main__":
    main()
