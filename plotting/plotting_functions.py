# SYSTEM IMPORTS

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider
from mpl_toolkits.mplot3d import Axes3D
import os
import sys

# PYTHON PROJECT IMPORTS

cd: str = os.path.abspath(os.path.dirname(__file__))
for d in [cd, os.path.join(cd, "..")]:
    if d not in sys.path:
        sys.path.append(d)

import utils.utils as utils

def plot_knee_height_and_frame(results_dict_list, sample_rate=1080):
    """
    Plots the average knee max height and the time from heel raise to knee raise max with individual data points and SEM bars.

    Args:
        results_dict_list (list): List of tuples, where the first item in each tuple is the knee max height and the second item is the sample index when the knee reached that height relative to the start of the delivery.
        sample_rate (int): The sample rate in frames per second (fps). Default is 1080 fps.
    """
    # Extract knee max heights and frame differences
    knee_max_heights = [result[0] for result in results_dict_list]
    frame_differences = [result[1] for result in results_dict_list]

    # Convert frame differences to time differences in seconds
    time_differences = [frame_diff / sample_rate for frame_diff in frame_differences]

    # Calculate the average and SEM
    avg_knee_max_height = np.mean(knee_max_heights)
    sem_knee_max_height = np.std(knee_max_heights) / np.sqrt(len(knee_max_heights))

    avg_time_difference = np.mean(time_differences)
    sem_time_difference = np.std(time_differences) / np.sqrt(len(time_differences))

    # Create the plot
    fig, axes = plt.subplots(1, 2, figsize=(12, 6))

    # Plot knee max height with SEM, with zorder for layering
    axes[0].bar(1, avg_knee_max_height, yerr=sem_knee_max_height, capsize=5, color='skyblue', label='Average Knee Max Height', alpha=0.7, zorder=1)
    axes[0].scatter([1] * len(knee_max_heights), knee_max_heights, color='k', alpha=0.6, label='Individual Data Points', zorder=2)
    axes[0].set_xticks([1])
    axes[0].set_xticklabels(['Knee Max Height'])
    axes[0].set_ylabel('Height (units)')
    axes[0].set_title('Knee Max Height with SEM')
    axes[0].legend()

    # Plot time differences with SEM, with zorder for layering
    axes[1].bar(1, avg_time_difference, yerr=sem_time_difference, capsize=5, color='lightgreen', label='Average Time Difference', alpha=0.7, zorder=1)
    axes[1].scatter([1] * len(time_differences), time_differences, color='k', alpha=0.6, label='Individual Data Points', zorder=2)
    axes[1].set_xticks([1])
    axes[1].set_xticklabels(['Time Difference'])
    axes[1].set_ylabel('Time (seconds)')
    axes[1].set_title('Time Difference with SEM')
    axes[1].legend()

    # Adjust y-axis limits for better focus on the data range
    axes[0].set_ylim(min(knee_max_heights) * 0.9, max(knee_max_heights) * 1.1)
    axes[1].set_ylim(min(time_differences) * 0.9, max(time_differences) * 1.1)

    plt.tight_layout()
    plt.show()


def interactive_hand_separation_plot(c3d_df: pd.DataFrame, p_throws: str, sample_rate: int = 1080):
    """
    Creates an interactive plot with the hand separation distance above a 3D scatter plot of all markers.

    Args:
        c3d_df (pd.DataFrame): DataFrame containing marker data.
        p_throws (str): 'R' for right-handed thrower, 'L' for left-handed thrower.
        sample_rate (int): Sample rate of the data in Hz (frames per second).
    """
    # Calculate smoothed hand separation distances
    smoothed_distances = utils.calculate_hand_separation(c3d_df, p_throws)
    hand_separation_frame = utils.find_hand_separation(smoothed_distances)

    # Extract 3D positions from the DataFrame
    marker_columns = [col for col in c3d_df.columns if col.endswith(('_x', '_y', '_z'))]
    num_markers = len(marker_columns) // 3
    num_frames = len(c3d_df)
    marker_positions = np.empty((3, num_markers, num_frames))

    for i in range(num_markers):
        marker_positions[0, i, :] = c3d_df.filter(like=f'_x').iloc[:, i]
        marker_positions[1, i, :] = c3d_df.filter(like=f'_y').iloc[:, i]
        marker_positions[2, i, :] = c3d_df.filter(like=f'_z').iloc[:, i]

    # Find the indices of RFIN and LFIN dynamically
    rfin_index = [i for i, col in enumerate(c3d_df.columns) if 'RFIN' in col][0] // 3
    lfin_index = [i for i, col in enumerate(c3d_df.columns) if 'LFIN' in col][0] // 3


    # Create the figure and axes
    fig = plt.figure(figsize=(10, 8))

    # Create the distance plot
    ax_dist = fig.add_subplot(211)
    dist_line, = ax_dist.plot(smoothed_distances, label='Smoothed Distance Between Hands')
    vertical_line = ax_dist.axvline(0, color='k', linestyle='--', label='Current Frame')
    if hand_separation_frame != -1:
        ax_dist.axvline(hand_separation_frame, color='r', linestyle='--', label='Hand Separation Frame')
    ax_dist.set_title('Distance Between RFIN and LFIN Over Time')
    ax_dist.set_xlabel('Frame')
    ax_dist.set_ylabel('Distance')
    ax_dist.legend()

    # Create the 3D scatter plot
    ax_3d = fig.add_subplot(212, projection='3d')
    # Create the 3D scatter plot
    sc = ax_3d.scatter(
        marker_positions[0, :, 0],
        marker_positions[1, :, 0],
        marker_positions[2, :, 0],
        c='blue', alpha=0.5, label='Other Markers'
    )
    sc_po = ax_3d.scatter(
        [marker_positions[0, rfin_index, 0], marker_positions[0, lfin_index, 0]],
        [marker_positions[1, rfin_index, 0], marker_positions[1, lfin_index, 0]],
        [marker_positions[2, rfin_index, 0], marker_positions[2, lfin_index, 0]],
        c='red', alpha=1, label='RFIN and LFIN'
    )

    ax_3d.set_xlabel('X')
    ax_3d.set_ylabel('Y')
    ax_3d.set_zlabel('Z')
    ax_3d.set_title('3D Movement of Markers Over Time')
    ax_3d.legend()

    # Add a slider for time points
    slider_ax = plt.axes([0.25, 0.01, 0.65, 0.03], facecolor='lightgoldenrodyellow')
    slider = Slider(slider_ax, 'Time', 0, num_frames - 1, valinit=0, valstep=1)

    # Update function
    def update(val):
        frame = int(slider.val)
        sc._offsets3d = (marker_positions[0, :, frame], marker_positions[1, :, frame], marker_positions[2, :, frame])
        sc_po._offsets3d = (
            [marker_positions[0, rfin_index, frame], marker_positions[0, lfin_index, frame]],
            [marker_positions[1, rfin_index, frame], marker_positions[1, lfin_index, frame]],
            [marker_positions[2, rfin_index, frame], marker_positions[2, lfin_index, frame]]
        )
        vertical_line.set_xdata(frame)
        fig.canvas.draw_idle()

    # Connect the slider to the update function
    slider.on_changed(update)

    plt.show()