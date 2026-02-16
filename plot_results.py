import matplotlib.pyplot as plt

# Data from your simulation output
hours = list(range(24))
abandoned_counts = [0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 4, 4, 4, 4, 4, 4, 4, 4, 4, 1, 0, 0, 0, 0]

def plot_figure_7_replication():
    plt.figure(figsize=(10, 6))
    
    # Plotting the line with markers
    plt.plot(hours, abandoned_counts, marker='s', linestyle='-', color='purple', label='M0 (Proposed Approach)')
    
    # Formatting to match the paper style roughly
    plt.title('Replication of Fig. 7: Number of Abandoned Applications per Hour')
    plt.xlabel('Time of Day (Hour)')
    plt.ylabel('Count of Abandoned Applications')
    plt.grid(True, which='both', linestyle='--', linewidth=0.5)
    plt.xticks(range(0, 25, 2)) # X-axis steps
    plt.yticks(range(0, max(abandoned_counts) + 2)) # Y-axis steps
    plt.legend()
    
    # Save and Show
    plt.savefig('replication_fig_7.png')
    print("Plot saved as 'replication_fig_7.png'")
    plt.show()

if __name__ == "__main__":
    plot_figure_7_replication()