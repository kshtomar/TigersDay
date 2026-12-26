import argparse
import math
from pathlib import Path
import time

import numpy as np
import torch
import torch.nn.functional as F

from ai.batch import pool, run
from ai.neural import AlphaTiger, adamw, export, save_checkpoint
from ai.play import Player
from ai.curriculum import stage_full_game
from ai.train import NOISE, WORKERS
from game.constants import MOVE_VECTOR_LENGTH

# best for 45M simturns of games, 1e-2 was better at 11M
LR = 5e-3
WARMUP = 300
BATCH_SIZE = 1024
EPOCHS = 8
# only to watch the loss
VAL_SPLIT = 0.01
SHARD_GAMES = 1000
# moves at temperature 1, three per game turn
CUTOFF = 12
CACHE_DIR = Path('checkpoints/distill')
OUTPUT_PATH = CACHE_DIR / 'student.pt'
LAMBDA = 0.95
# hopefully this is maximum occurring legal moves per turn
LEGAL_WIDTH = 128
FIELDS = ('states', 'moves', 'values', 'probs', 'game_ids')


def td_lambda(values, outcome):
    # each position learns from the searches after it, not its own
    targets = np.empty(len(values), dtype=np.float32)
    target = outcome
    for t in range(len(values) - 1, -1, -1):
        targets[t] = target
        target = (1 - LAMBDA) * values[t] + LAMBDA * target
    return targets


def compact(masks, policies):
    widest = masks.sum(axis=1).max()
    assert widest <= LEGAL_WIDTH, widest
    # stable sort to bring legal moves first (False -> True)
    moves = np.argsort(~masks, axis=1, kind='stable')[:, :LEGAL_WIDTH]
    legal = np.take_along_axis(masks, moves, axis=1)
    probs = np.take_along_axis(policies, moves, axis=1).astype(np.float32)
    # phantom index 1 above true maximum is MOVE_VECTOR_LENGTH
    return np.where(legal, moves, MOVE_VECTOR_LENGTH).astype(np.int16), probs


def expand(moves, probs):
    moves = moves.long()
    # scatter into dropped extra column to handle phantom index
    dense = torch.zeros(len(moves), MOVE_VECTOR_LENGTH + 1, device=moves.device)
    policy = dense.scatter(1, moves, probs)[:, :-1]
    mask = dense.bool().scatter(1, moves, True)[:, :-1]
    return mask, policy


# the teacher plays itself, with every move searched in full
def collect_games(conns, teacher, first, count, sims, seed):
    player = Player('teacher', sims, noise=NOISE)
    jobs = [(stage_full_game(), (player,), seed + game_id, CUTOFF) for game_id in range(first, first + count)]
    games = run(conns, {'teacher': teacher}, jobs)
    positions = [position for _, _, played in games for position in played]
    moves, probs = compact(np.array([position.legal for position in positions]),
                           np.array([position.policy for position in positions]))
    return {
        'states': np.array([position.vector for position in positions], dtype=np.uint8),
        'moves': moves,
        # Blend true outcome with teacher predicted value
        'values': np.concatenate([td_lambda([position.value for position in played], winner)
                                  for winner, _, played in games]),
        'probs': probs,
        'game_ids': np.repeat(np.arange(first, first + count), [len(played) for _, _, played in games])
    }


def collect_dataset(teacher, games, sims, seed, workers):
    shard_dir = CACHE_DIR / f"search_{teacher}_{sims}s_{seed}"
    shard_dir.mkdir(parents=True, exist_ok=True)
    network = Path(f"ai/models/pt2/{teacher}.pt2").read_bytes()

    shards = []
    with pool(workers) as conns:
        for first in range(0, games, SHARD_GAMES):
            out = shard_dir / f"{first:06d}.npz"
            shards.append(out)
            # Reuse if teacher already played
            if not out.exists():
                tmp = out.with_suffix('.tmp.npz')
                np.savez_compressed(tmp, **collect_games(conns, network, first, SHARD_GAMES, sims, seed))
                tmp.replace(out)
    return shards


def load_dataset(shards):
    directory = shards[0].parent / 'mapped'
    directory.mkdir(parents=True, exist_ok=True)
    counts = []
    for path in shards:
        with np.load(path) as data:
            counts.append(len(data['values']))
    total = sum(counts)
    with np.load(shards[0]) as data:
        for key in FIELDS:
            example = data[key]
            mapped = np.lib.format.open_memmap(directory / f'{key}.npy', mode='w+',
                dtype=example.dtype, shape=(total, *example.shape[1:]))
            mapped._mmap.close()
    offset = 0
    for path, count in zip(shards, counts):
        with np.load(path) as data:
            for key in FIELDS:
                mapped = np.load(directory / f'{key}.npy', mmap_mode='r+')
                mapped[offset:offset + count] = data[key]
                mapped.flush()
                mapped._mmap.close()
        offset += count
    return {key: directory / f'{key}.npy' for key in FIELDS}


def read_rows(path, indices):
    mapped = np.load(path, mmap_mode='r')
    try:
        return mapped[indices]
    finally:
        # Global random reads otherwise accumulate resident pages across epochs.
        mapped._mmap.close()


def stream_batches(data, indices):
    for start in range(0, len(indices), BATCH_SIZE):
        idx = indices[start:start + BATCH_SIZE]
        x, moves, v, probs = (torch.from_numpy(read_rows(data[key], idx)) for key in FIELDS[:-1])
        m, p = expand(moves, probs)
        yield x.float(), m, v[:, None], p


def compute_loss(model, x, m, v, p):
    pv, lg = model(x, value_logits=True)
    lv = F.binary_cross_entropy_with_logits(pv, (v + 1) / 2)
    lp = F.kl_div(F.log_softmax(lg.masked_fill(~m, -1e9), dim=-1), p, reduction='batchmean')
    return lv, lp


@torch.no_grad()
def evaluate(student, data, indices, device):
    student.eval()
    tot_v, tot_p, count = 0.0, 0.0, 0
    for x, m, v, p in stream_batches(data, indices):
        x, m, v, p = (t.to(device) for t in (x, m, v, p))
        lv, lp = compute_loss(student, x, m, v, p)
        tot_v += lv.item() * len(x)
        tot_p += lp.item() * len(x)
        count += len(x)
    return tot_v / count, tot_p / count


def train_student(student, data, device, seed):
    rng = np.random.default_rng(seed)
    game_ids = np.load(data['game_ids'])
    games = np.unique(game_ids)
    rng.shuffle(games)
    val_games = games[:int(len(games) * VAL_SPLIT)]
    val_mask = np.isin(game_ids, val_games)
    validation, training = np.flatnonzero(val_mask), np.flatnonzero(~val_mask)

    opt = adamw(student, LR)
    # Linear decay to zero by the last step
    steps = EPOCHS * math.ceil(len(training) / BATCH_SIZE)
    sched = torch.optim.lr_scheduler.LambdaLR(opt, lambda step: min(1, (step + 1) / WARMUP) * (1 - step / steps))

    for ep in range(1, EPOCHS + 1):
        student.train()
        rng.shuffle(training)
        for x, m, v, p in stream_batches(data, training):
            x, m, v, p = (t.to(device) for t in (x, m, v, p))
            lv, lp = compute_loss(student, x, m, v, p)
            opt.zero_grad()
            (lv + lp).backward()
            opt.step()
            sched.step()

        # Early stop if validation loss not improving
        val_v, val_p = evaluate(student, data, validation, device)
        print(f"Epoch {ep:2d}: BCE={val_v:.4f}, KL={val_p:.4f}", flush=True)

    student.eval()
    return opt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--teacher', required=True)
    parser.add_argument('--games', type=int, required=True)
    parser.add_argument('--sims', type=int, required=True)
    parser.add_argument('--workers', type=int, default=WORKERS)
    parser.add_argument('--seed', type=int, default=110100)
    parser.add_argument('--device', default='cpu', choices=['cpu', 'mps', 'cuda'])
    args = parser.parse_args()

    if args.games % SHARD_GAMES != 0:
        parser.error(f"Games must be multiple of {SHARD_GAMES}")

    torch.set_num_threads(1)
    device = torch.device(args.device)

    started = time.monotonic()
    shards = collect_dataset(args.teacher, args.games, args.sims, args.seed, args.workers)
    data = load_dataset(shards)
    print(f"Dataset ready in {(time.monotonic() - started) / 60:.1f}m ({len(shards)} shards)")

    torch.manual_seed(args.seed)
    student = AlphaTiger().to(device)
    opt = train_student(student, data, device, args.seed)

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    save_checkpoint(student, opt, iteration=0, path=OUTPUT_PATH)
    OUTPUT_PATH.with_suffix('.pt2').write_bytes(export(student.cpu()))
    print(f"Saved checkpoint to {OUTPUT_PATH}")


if __name__ == '__main__':
    main()
