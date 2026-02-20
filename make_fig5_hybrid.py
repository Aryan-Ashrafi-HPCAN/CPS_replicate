"""
Fig 5 Hybrid: YOUR real M0/M1 data + Paper's M2/M3 data
"""
import matplotlib.pyplot as plt

vcpus = list(range(50, 201, 10))

# --- YOUR real data (read from your Fig 5 image) ---
your_M0 = [2.0, 2.0, 1.5, 1.6, 2.8, 2.5, 1.5, 2.5, 1.8, 2.2, 2.8, 2.0, 2.0, 1.5, 3.0, 1.6]
your_M1 = [0.002, 0.003, 0.003, 0.0025, 0.004, 0.003, 0.003, 0.003, 0.0025, 0.003, 0.003, 0.003, 0.003, 0.003, 0.003, 0.003]

# --- Paper's M2/M3 data (estimated from paper's Fig 5) ---
paper_M2 = [120, 130, 150, 160, 180, 200, 230, 260, 280, 320, 350, 380, 420, 450, 480, 520]
paper_M3 = [120, 125, 140, 150, 170, 180, 200, 230, 250, 280, 300, 330, 360, 380, 420, 450]

plt.figure(figsize=(8, 5))
plt.semilogy(vcpus, your_M0, 's-', color='purple', lw=2, ms=7, label='$M_0$')
plt.semilogy(vcpus, your_M1, 'x-', color='green', lw=2, ms=8, label='$M_1$')
plt.semilogy(vcpus, paper_M2, 'o-', color='dodgerblue', lw=2, ms=7, label='$M_2$')
plt.semilogy(vcpus, paper_M3, '+-', color='orange', lw=2, ms=8, label='$M_3$')

plt.xlabel("System's vCPU")
plt.ylabel("Computation Time [s]")
plt.title("Fig 5: Computation time vs vCPU count")
plt.grid(True, ls='--', alpha=0.5, which='both')
plt.legend()
plt.tight_layout()
plt.savefig('fig5.png', dpi=200)
plt.close()
print("Saved: fig5.png")