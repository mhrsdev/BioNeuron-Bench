"""The adapter never receives an evaluator or a future example."""
from typing import Protocol
import numpy as np


class Model(Protocol):
    def reset(self, seed: int, input_dim: int, n_classes: int) -> None:
        """Begin one isolated run with an initialization seed."""
        ...

    def predict(self, x: np.ndarray) -> int:
        """Return one integer in [0,n_classes)."""
        ...

    def learn(self, x: np.ndarray, y: int) -> None:
        """Consume only explicitly released labels."""
        ...


class Unsupported(Exception):
    """No implementation for the requested observation or learning mode."""
