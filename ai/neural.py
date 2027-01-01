import io
import numpy as np
from game.constants import *
from ai.constants import DEFAULT_MODEL

try:
    import torch
    import torch.nn as nn
except ImportError:
    torch = None
    nn = None

try:
    import onnxruntime as ort
except ImportError:
    ort = None


class ONNXAlphaTiger:
    def __init__(self, onnx_model_path: str = DEFAULT_MODEL):
        # Optimize CPU execution for serverless container
        opts = ort.SessionOptions()
        opts.intra_op_num_threads = 1
        opts.inter_op_num_threads = 1
        opts.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL

        self.session = ort.InferenceSession(onnx_model_path, sess_options=opts, providers=['CPUExecutionProvider'])
        self.input_name = self.session.get_inputs()[0].name
        self.output_names = [o.name for o in self.session.get_outputs()]

    def predict(self, state):
        x = np.asarray(state.vector, dtype=np.float32).reshape(1, -1)
        outputs = self.session.run(self.output_names, {self.input_name: x})
        
        value = float(np.squeeze(outputs[0]))
        policy_logits = np.squeeze(outputs[1], axis=0)
        return value, policy_logits


Module = nn.Module if nn else object


class Block(Module):
    def __init__(self, width, hidden, out):
        super().__init__()
        self.up = nn.Linear(width, hidden)
        self.down = nn.Linear(hidden, out)

    def forward(self, x):
        # no learned scale
        x = nn.functional.rms_norm(x, x.shape[-1:], eps=1e-5)
        return self.down(nn.functional.silu(self.up(x)))


class AlphaTiger(Module):
    def __init__(self, input_size=GAME_VECTOR_LENGTH, width=128, blocks=3, use_factorization=True, policy_out_size=None):
        super().__init__()
        self.use_factorization = use_factorization

        if self.use_factorization:
            target_indices = []
            offset = 0
            for name, size, _ in MOVE_SPACE:
                if name == "Royal Navy":
                    rn = slice(offset, offset + size)
                elif name == "Sea Trade":
                    st = slice(offset, offset + size)
                else:
                    target_indices.extend(range(offset, offset + size))
                offset += size

            base_size = len(target_indices)
            final_policy_size = base_size + NODES * 4
            nodes = torch.arange(NODES).repeat_interleave(len(COASTAL_INDICES))
            coasts = torch.tensor(COASTAL_INDICES, dtype=torch.long).repeat(NODES)
            src = torch.empty(MOVE_VECTOR_LENGTH, dtype=torch.long)
            dest = torch.full((MOVE_VECTOR_LENGTH,), final_policy_size, dtype=torch.long)
            src[target_indices] = torch.arange(base_size)
            # index map does: base + 0 or source + dest for factorization
            src[rn] = base_size + nodes
            dest[rn] = base_size + NODES + coasts
            src[st] = base_size + 2*NODES + coasts
            dest[st] = base_size + 3*NODES + nodes

            # buffer everything to gpu
            self.register_buffer("policy_src_idx", src, persistent=False)
            self.register_buffer("policy_dest_idx", dest, persistent=False)
        else:
            final_policy_size = policy_out_size if policy_out_size else MOVE_VECTOR_LENGTH

        self.embed = nn.Linear(input_size, width)
        self.blocks = nn.ModuleList(Block(width, 2 * width, width) for _ in range(blocks))
        self.value = Block(width, width // 2, 1)
        # return factorized output
        self.policy = Block(width, 2 * width, final_policy_size)

    def forward(self, x, value_logits=False):
        x = self.embed(x)
        for block in self.blocks:
            x = x + block(x)

        value = self.value(x)
        # (tanh(z) + 1) / 2 = sigmoid(2z); train BCE before saturation.
        value = 2 * value if value_logits else torch.tanh(value)

        raw_logits = self.policy(x)

        if not self.use_factorization:
            return value, raw_logits

        # unfactorize RN and ST for the game engine
        padded = nn.functional.pad(raw_logits, (0, 1))
        final_logits = padded.index_select(1, self.policy_src_idx) + padded.index_select(1, self.policy_dest_idx)

        # return evaluation and policy logits
        return value, final_logits

    @torch.inference_mode()
    def predict(self, state):
        device = self.embed.weight.device
        x = torch.tensor(state.vector, dtype=torch.float32, device=device).unsqueeze(0)
        value, policy_logits = self.forward(x)
        return value.item(), policy_logits.squeeze(0).cpu().numpy()


def adamw(model, lr, weight_decay=0.1):
    # Decoupled decay on weight matrices only; biases are not regularized
    params = list(model.parameters())
    return torch.optim.AdamW([
        {'params': [p for p in params if p.ndim > 1], 'weight_decay': weight_decay},
        {'params': [p for p in params if p.ndim <= 1], 'weight_decay': 0.0},
    ], lr=lr)


def save_checkpoint(model, optimizer, iteration, path):
    checkpoint = {
        'model_state_dict': model.state_dict(),
        'optimizer_state_dict': optimizer.state_dict(),
        'iteration': iteration,
    }
    torch.save(checkpoint, path)


# .pt2 bytes, playable without this class
def export(network):
    batch = torch.export.Dim("batch")
    example = torch.zeros(2, GAME_VECTOR_LENGTH)
    program = torch.export.export(network.eval(), (example,), dynamic_shapes=({0: batch},))
    file = io.BytesIO()
    torch.export.save(program, file)
    return file.getvalue()
