"""Keras subclassed model: text -> binary priority (high vs low)."""

from __future__ import annotations

from tensorflow import keras
from tensorflow.keras import layers


@keras.utils.register_keras_serializable(package="app", name="TaskPriorityClassifier")
class TaskPriorityClassifier(keras.Model):
    def __init__(
        self,
        max_features: int = 256,
        sequence_length: int = 32,
        **kwargs,
    ) -> None:
        super().__init__(**kwargs)
        self.max_features = int(max_features)
        self.sequence_length = int(sequence_length)
        self.vectorize = layers.TextVectorization(
            max_tokens=self.max_features,
            output_mode="int",
            output_sequence_length=self.sequence_length,
        )
        self.embedding = layers.Embedding(self.max_features + 1, 32, mask_zero=True)
        self.pool = layers.GlobalAveragePooling1D()
        self.dense1 = layers.Dense(16, activation="relu")
        self.dense2 = layers.Dense(1, activation="sigmoid")

    def call(self, inputs, training=None, mask=None):
        x = self.vectorize(inputs)
        x = self.embedding(x)
        x = self.pool(x)
        x = self.dense1(x)
        return self.dense2(x)

    def get_config(self):
        config = super().get_config()
        config.update(
            {
                "max_features": self.max_features,
                "sequence_length": self.sequence_length,
            }
        )
        return config

    @classmethod
    def from_config(cls, config):
        config = dict(config)
        max_features = config.pop("max_features")
        sequence_length = config.pop("sequence_length")
        return cls(max_features=max_features, sequence_length=sequence_length, **config)
