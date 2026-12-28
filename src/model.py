import torch
import torch.nn as nn


class LSTMRegressor(nn.Module):
    def __init__(self, n_features=28, hidden=64, layers=2, dropout=0.2):
        super().__init__()
        self.lstm = nn.LSTM(n_features, hidden, num_layers=layers,
                            batch_first=True, dropout=dropout)
        self.head = nn.Sequential(nn.Linear(hidden, 32), nn.ReLU(), nn.Linear(32, 1))

    def forward(self, x):
        out, _ = self.lstm(x)           # out: (batch, 30, hidden)
        return self.head(out[:, -1, :]).squeeze(-1)   # use the last time step


def load_model(path):
    model = LSTMRegressor()
    state = torch.load(path, map_location="cpu")
    model.load_state_dict(state)
    model.eval()
    return model