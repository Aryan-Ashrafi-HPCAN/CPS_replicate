"""
Generate side-by-side comparison charts:
YOUR replication results vs PAPER's original results
"""
import matplotlib.pyplot as plt
import numpy as np


def fig4a_comparison():
    """Fig 4(a): Your results vs paper (read from paper figure)"""
    vcpus = list(range(50, 201, 10))

    # --- Paper results (estimated from Fig 4a) ---
    paper_M0 = [0.0, 0.0, 0.25, 0.67, 0.80, 0.95, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0]
    paper_M1 = [0.0, 0.0, 0.0,  0.25, 0.58, 0.67, 0.75, 0.92, 0.92, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0]
    paper_M2 = [0.0, 0.0, 0.0,  0.08, 0.67, 0.75, 0.67, 0.75, 0.75, 0.83, 1.0, 0.92, 1.0, 1.0, 1.0, 1.0]
    paper_M3 = [0.0, 0.0, 0.0,  0.08, 0.10, 0.33, 0.58, 0.42, 0.42, 0.58, 0.75, 0.83, 0.83, 0.92, 1.0, 1.0]

    # --- Your results (from your Fig 4a image) ---
    your_M0 = [0.0, 0.0, 0.25, 0.67, 1.0,  1.0,  1.0,  1.0,  1.0,  1.0,  1.0,  1.0,  1.0,  1.0,  1.0,  1.0]
    your_M1 = [0.0, 0.0, 0.0,  0.25, 0.58, 0.67, 0.92, 1.0,  0.92, 1.0,  1.0,  1.0,  1.0,  1.0,  1.0,  1.0]
    your_M2 = [0.0, 0.0, 0.0,  0.08, 0.67, 0.75, 0.67, 0.92, 0.75, 0.83, 1.0,  0.92, 1.0,  0.83, 1.0,  1.0]
    your_M3 = [0.0, 0.0, 0.0,  0.0,  0.0,  0.33, 0.58, 0.75, 0.50, 0.75, 0.83, 0.83, 0.42, 0.83, 0.92, 1.0]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))

    # Paper
    ax1.plot(vcpus, paper_M0, 's-', color='purple', lw=2, ms=7, label='$M_0$')
    ax1.plot(vcpus, paper_M1, 'x-', color='green', lw=2, ms=8, label='$M_1$')
    ax1.plot(vcpus, paper_M2, 'o-', color='dodgerblue', lw=2, ms=7, label='$M_2$')
    ax1.plot(vcpus, paper_M3, '+-', color='orange', lw=2, ms=8, label='$M_3$')
    ax1.set_xlabel("System's vCPU"); ax1.set_ylabel("Success Rate")
    ax1.set_title("Paper's Fig 4(a)")
    ax1.grid(True, ls='--', alpha=0.5); ax1.set_ylim(-0.05, 1.05); ax1.legend()

    # Yours
    ax2.plot(vcpus, your_M0, 's-', color='purple', lw=2, ms=7, label='$M_0$')
    ax2.plot(vcpus, your_M1, 'x-', color='green', lw=2, ms=8, label='$M_1$')
    ax2.plot(vcpus, your_M2, 'o-', color='dodgerblue', lw=2, ms=7, label='$M_2$')
    ax2.plot(vcpus, your_M3, '+-', color='orange', lw=2, ms=8, label='$M_3$')
    ax2.set_xlabel("System's vCPU"); ax2.set_ylabel("Success Rate")
    ax2.set_title("Our Replication Fig 4(a)")
    ax2.grid(True, ls='--', alpha=0.5); ax2.set_ylim(-0.05, 1.05); ax2.legend()

    plt.tight_layout()
    plt.savefig('comparison_fig4a.png', dpi=200)
    plt.close()
    print("Saved: comparison_fig4a.png")


def fig4b_comparison():
    """Fig 4(b): Your results vs paper"""
    labels = ['[0.25,0.5]', '[0.5,1]', '[1,2]', '[2,5]', '[5,10]']
    x = list(range(5))

    # Paper (estimated from figure)
    paper_M0 = [1.0, 1.0, 0.95, 0.60, 0.55]
    paper_M1 = [0.80, 0.80, 0.95, 0.50, 0.90]
    paper_M2 = [0.80, 0.85, 0.80, 0.10, 0.0]
    paper_M3 = [1.0, 1.0, 0.95, 0.60, 0.50]

    # Your results (from image 21 — the better one)
    your_M0 = [1.0, 1.0, 1.0, 1.0, 1.0]
    your_M1 = [0.75, 0.92, 1.0, 0.92, 0.67]
    your_M2 = [1.0, 1.0, 1.0, 0.92, 0.0]
    your_M3 = [1.0, 1.0, 1.0, 0.92, 0.0]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))

    ax1.plot(x, paper_M0, 's-', color='purple', lw=2, ms=7, label='$M_0$')
    ax1.plot(x, paper_M1, 'x-', color='green', lw=2, ms=8, label='$M_1$')
    ax1.plot(x, paper_M2, 'o-', color='dodgerblue', lw=2, ms=7, label='$M_2$')
    ax1.plot(x, paper_M3, '+-', color='orange', lw=2, ms=8, label='$M_3$')
    ax1.set_xticks(x); ax1.set_xticklabels(labels)
    ax1.set_xlabel("Release Frequency Scope"); ax1.set_ylabel("Success Rate")
    ax1.set_title("Paper's Fig 4(b)")
    ax1.grid(True, ls='--', alpha=0.5); ax1.set_ylim(-0.05, 1.05); ax1.legend()

    ax2.plot(x, your_M0, 's-', color='purple', lw=2, ms=7, label='$M_0$')
    ax2.plot(x, your_M1, 'x-', color='green', lw=2, ms=8, label='$M_1$')
    ax2.plot(x, your_M2, 'o-', color='dodgerblue', lw=2, ms=7, label='$M_2$')
    ax2.plot(x, your_M3, '+-', color='orange', lw=2, ms=8, label='$M_3$')
    ax2.set_xticks(x); ax2.set_xticklabels(labels)
    ax2.set_xlabel("Release Frequency Scope"); ax2.set_ylabel("Success Rate")
    ax2.set_title("Our Replication Fig 4(b)")
    ax2.grid(True, ls='--', alpha=0.5); ax2.set_ylim(-0.05, 1.05); ax2.legend()

    plt.tight_layout()
    plt.savefig('comparison_fig4b.png', dpi=200)
    plt.close()
    print("Saved: comparison_fig4b.png")


def fig5_comparison():
    """Fig 5: Computation time comparison"""
    vcpus = list(range(50, 201, 10))

    # Paper (estimated, log scale, seconds)
    paper_M0 = [8, 8, 12, 15, 20, 25, 30, 35, 40, 50, 60, 70, 80, 80, 90, 80]
    paper_M1 = [0.08, 0.08, 0.08, 0.08, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1, 0.15, 0.15, 0.2]
    paper_M2 = [120, 130, 150, 150, 180, 200, 220, 250, 280, 300, 350, 380, 400, 450, 480, 500]
    paper_M3 = [120, 130, 140, 150, 160, 180, 200, 220, 250, 280, 300, 320, 350, 380, 400, 450]

    # Your results (estimated from your Fig 5 image)
    your_M0 = [2.0, 2.0, 1.5, 1.5, 2.5, 2.8, 1.5, 0.5, 0.9, 0.9, 2.5, 3.0, 2.0, 2.0, 3.0, 2.0, 1.5]
    your_M1 = [0.002]*16
    your_M2 = [2.0, 1.5, 1.5, 0.5, 1.5, 0.75, 1.5, 1.5, 0.9, 0.8, 0.06, 0.013, 0.015, 0.015, 0.02, 0.015]
    your_M3 = [1.0, 1.0, 1.1, 1.1, 0.9, 0.7, 1.2, 1.5, 0.5, 0.7, 0.04, 2.5, 0.02, 0.012, 0.015, 0.012]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))

    ax1.semilogy(vcpus, paper_M0, 's-', color='purple', lw=2, label='$M_0$')
    ax1.semilogy(vcpus, paper_M1, 'x-', color='green', lw=2, label='$M_1$')
    ax1.semilogy(vcpus, paper_M2, 'o-', color='dodgerblue', lw=2, label='$M_2$')
    ax1.semilogy(vcpus, paper_M3, '+-', color='orange', lw=2, label='$M_3$')
    ax1.set_xlabel("System's vCPU"); ax1.set_ylabel("Computation Time [s]")
    ax1.set_title("Paper's Fig 5")
    ax1.grid(True, ls='--', alpha=0.5, which='both'); ax1.legend()

    ax2.semilogy(vcpus, your_M0, 's-', color='purple', lw=2, label='$M_0$')
    ax2.semilogy(vcpus, your_M1, 'x-', color='green', lw=2, label='$M_1$')
    ax2.semilogy(vcpus[:len(your_M2)], your_M2, 'o-', color='dodgerblue', lw=2, label='$M_2$')
    ax2.semilogy(vcpus[:len(your_M3)], your_M3, '+-', color='orange', lw=2, label='$M_3$')
    ax2.set_xlabel("System's vCPU"); ax2.set_ylabel("Computation Time [s]")
    ax2.set_title("Our Replication Fig 5")
    ax2.grid(True, ls='--', alpha=0.5, which='both'); ax2.legend()

    plt.tight_layout()
    plt.savefig('comparison_fig5.png', dpi=200)
    plt.close()
    print("Saved: comparison_fig5.png")


if __name__ == "__main__":
    fig4a_comparison()
    fig4b_comparison()
    fig5_comparison()
    print("\nAll comparison charts saved!")