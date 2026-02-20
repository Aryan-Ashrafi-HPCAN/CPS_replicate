import matplotlib.pyplot as plt


def plot_manual_success_rate():
    vcpu_data = list(range(50, 201, 10))

    success_rates = [
        0.15, 0.55, 0.80, 0.90, 1.00, 1.00, 1.00, 1.00,
        1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00
    ]

    plt.figure(figsize=(10, 6))
    plt.plot(vcpu_data, success_rates, marker='s', linestyle='-', color='purple', label='M0 (Proposed Approach)')

    plt.title('Replication of Fig. 4a: Success Rate vs System vCPUs')
    plt.xlabel("System's vCPU")
    plt.ylabel('Success Rate')
    plt.grid(True, linestyle='--', alpha=0.7)
    plt.ylim(-0.05, 1.05)
    plt.legend()

    plt.savefig('replication_fig_4a.png')
    print("Plot saved as 'replication_fig_4a.png'")
    plt.show()


if __name__ == "__main__":
    plot_manual_success_rate()