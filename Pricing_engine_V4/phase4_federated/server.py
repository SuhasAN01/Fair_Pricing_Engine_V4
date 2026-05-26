import numpy as np
import matplotlib.pyplot as plt
from client import run_all_clients


def federated_average(preds_list):
    min_len = min(len(p) for p in preds_list)
    preds_list = [p[:min_len] for p in preds_list]

    return np.mean(np.vstack(preds_list), axis=0)


def add_dp_noise(preds, epsilon=1.0):
    noise = np.random.normal(0, 1/epsilon, size=preds.shape)
    return preds + noise


def plot_results(actual, fed, dp):
    plt.figure(figsize=(8,5))

    plt.plot(actual[:100], label="Actual")
    plt.plot(fed[:100], label="FedAvg")
    plt.plot(dp[:100], label="With DP")

    plt.legend()
    plt.title("Federated Learning + Differential Privacy")
    plt.grid()

    plt.savefig("result.png")
    plt.show()


def run_server():
    print("\n[SERVER] Running...")

    preds, actuals = run_all_clients()

    fed = federated_average(preds)
    dp = add_dp_noise(fed, epsilon=1.0)

    actual = actuals[0][:len(fed)]

    mae_no_dp = np.mean(np.abs(actual - fed))
    mae_dp = np.mean(np.abs(actual - dp))

    print("\n========================")
    print("RESULTS")
    print("========================")
    print(f"MAE (No DP): {mae_no_dp:.4f}")
    print(f"MAE (With DP): {mae_dp:.4f}")

    plot_results(actual, fed, dp)


if __name__ == "__main__":
    run_server()