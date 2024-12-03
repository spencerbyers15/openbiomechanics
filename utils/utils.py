# Python imports
from typing import Dict
from collections import defaultdict
import sqlite3
from pprint import pprint
from typing import List, Any
import pandas as pd
import ast
import ezc3d
import numpy as np
import os
import sys
from scipy.interpolate import interp1d
import time
import matplotlib.pyplot as plt
from scipy.signal import savgol_filter
from matplotlib.widgets import Slider
from mpl_toolkits.mplot3d import Axes3D

# PYTHON PROJECT IMPORTS

cd: str = os.path.abspath(os.path.dirname(__file__))
for d in [cd, os.path.join(cd, "..")]:
    if d not in sys.path:
        sys.path.append(d)

from plotting import plotting_functions as plt_funcs

def convert_c3d_to_df(c3d_path):
    print(f"Loading {c3d_path}")

    c3d = ezc3d.c3d(c3d_path)
    
    # Get the data points
    data_points_xyz = c3d['data']['points']
    
    # Get the labels for the points
    labels = c3d['parameters']['POINT']['LABELS']['value']

    # print(data_points_xyz.shape)
    # Get the analog signals
    analog_signals = c3d['data']['analogs']
    # print(analog_signals.shape)

    analog_labels = c3d['parameters']['ANALOG']['LABELS']['value']
    
    # Get the original time points
    original_time_points = np.arange(data_points_xyz.shape[2])
    
    # Define the new time points for upsampling
    upsample_factor = int(analog_signals.shape[2] / data_points_xyz.shape[2])
    new_time_points = np.linspace(0, data_points_xyz.shape[2] - 1, data_points_xyz.shape[2] * upsample_factor)

    # Upsample the data points using linear interpolation
    upsampled_data_points_xyz = np.zeros((data_points_xyz.shape[0], data_points_xyz.shape[1], len(new_time_points)))
    for i in range(data_points_xyz.shape[0]):
        for j in range(data_points_xyz.shape[1]):
            interp_func = interp1d(original_time_points, data_points_xyz[i, j, :], kind='linear')
            upsampled_data_points_xyz[i, j, :] = interp_func(new_time_points)
    
    upsampled_data_points_xyz = savgol_filter(upsampled_data_points_xyz, window_length=37, polyorder=2, axis=2)
    # Print the upsampled data shapes
    
    # print(f"Upsampled data points shape for {file}: {upsampled_data_points_xyz.shape}")
    # print(f"If 0 there is a match for {file}: {upsampled_data_points_xyz.shape[2] - analog_signals.shape[2]}") 
    

    # Lets chuck all of this data into a pandas dataframe, with columns being labels from the xyz labels and analog labels and rows being the time points

    # First make a list for the column names

    column_names = []
    for label in labels:
        # print(label)
        column_names.append(label+ '_x')
        column_names.append(label+ '_y')
        column_names.append(label+ '_z')
    for label in analog_labels:
        # print(label)
        column_names.append(label)

    # Now make a list for the rows
    rows = []

    # first row should be the upsampled_data_points_xyz[0 (corresponding to x), 0 (corresponding to first label), : (all time points)]
    # second row should be the upsampled_data_points_xyz[1 (corresponding to y), 0 (corresponding to first label), : (all time points)]
    # third row should be the upsampled_data_points_xyz[2 (corresponding to z), 0 (corresponding to first label), : (all time points)]
    # fourth row should be the upsampled_data_points_xyz[0 (corresponding to x), 1 (corresponding to second label), : (all time points)]

    for i in range(upsampled_data_points_xyz.shape[1]):
        for j in range(upsampled_data_points_xyz.shape[0]):
            if j == 3:
                continue
            else:
                data = upsampled_data_points_xyz[j, i, :]
                # print(data.shape)
                # time.sleep(0.1)

                rows.append(data)
    
    for i in range(analog_signals.shape[1]):
        data = analog_signals[0, i, :]
        # print(data.shape)
        # time.sleep(0.1)
        rows.append(data)

    # make a dataframe with rows and columns
    
    # Ensure all arrays have the same shape
    assert all(arr.shape == rows[0].shape for arr in rows)

    dataframe_arrays = np.vstack(rows).T
    
    return pd.DataFrame(dataframe_arrays, columns=column_names)

def build_dict(row: sqlite3.Row,
               results_dict: Dict,
               dfs_list: List[pd.DataFrame]) -> None:
    """
    Recursively builds a nested dictionary for query results.

    Args:
        row (sqlite3.Row): The current row of data from the SQL query.
        results_dict (Dict): The dictionary to store grouped results.
        dfs_list (List[pd.DataFrame]): List of dataframes to extract rows from based on start and end indices.
    """
    # Unpack row values
    pid, weight, height, p_throws, level, pitch_num, pitch_type, pitch_speed, full_c3d, energy_flow, force_plate, forces_moments, joint_angles, joint_velos, landmarks, poi_metrics = tuple(row)
    
    # Convert c3d file to DataFrame, assuming `convert_c3d_to_df` handles None safely
    c3d_df = convert_c3d_to_df(full_c3d) if full_c3d is not None else None
    
    # Conditional slicing for each DataFrame, safely handling None values
    energy_flow_df = (dfs_list[0].iloc[int(ast.literal_eval(energy_flow)[1]):int(ast.literal_eval(energy_flow)[2]) + 1]
                      if ast.literal_eval(energy_flow) is not None else None)
    force_plate_df = (dfs_list[1].iloc[int(ast.literal_eval(force_plate)[1]):int(ast.literal_eval(force_plate)[2]) + 1]
                      if ast.literal_eval(force_plate) is not None else None)
    forces_moments_df = (dfs_list[2].iloc[int(ast.literal_eval(forces_moments)[1]):int(ast.literal_eval(forces_moments)[2]) + 1]
                         if ast.literal_eval(forces_moments) is not None else None)
    joint_angles_df = (dfs_list[3].iloc[int(ast.literal_eval(joint_angles)[1]):int(ast.literal_eval(joint_angles)[2]) + 1]
                       if ast.literal_eval(joint_angles) is not None else None)
    joint_velos_df = (dfs_list[4].iloc[int(ast.literal_eval(joint_velos)[1]):int(ast.literal_eval(joint_velos)[2]) + 1]
                      if ast.literal_eval(joint_velos) is not None else None)
    landmarks_df = (dfs_list[5].iloc[int(ast.literal_eval(landmarks)[1]):int(ast.literal_eval(landmarks)[2]) + 1]
                    if ast.literal_eval(landmarks) is not None else None)
    poi_metrics_df = (dfs_list[0].iloc[int(ast.literal_eval(poi_metrics)[1]):int(ast.literal_eval(poi_metrics)[2]) + 1]
                      if ast.literal_eval(poi_metrics) is not None else None)

    # Initialize the list for the pitcher if it doesn't exist
    if pid not in results_dict:
        results_dict[pid] = []

    # Append each row as a tuple in the list for the respective pitcher ID
    results_dict[pid].append((
        height, weight, p_throws, level, pitch_num, pitch_type, pitch_speed,
        c3d_df, energy_flow_df, force_plate_df, forces_moments_df,
        joint_angles_df, joint_velos_df, landmarks_df, poi_metrics_df
    ))

def execute_query(db_path: str, query: str) -> Dict:

    """
    Executes a SQL query and structures the result into a nested dictionary.
    
    Args:
        db_path (str): Path to the SQLite database file.
        query (str): SQL query to execute.
        groups (List[str]): List of group levels for data structuring.
        params (List[Any], optional): Parameters for the SQL query.
    
    Returns:
        Dict: A nested dictionary with 'pid' as the outer key pointing to lists of pitch tuples.
    """
    print('Running SQL query')
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    results_dict = {}
    try:
        cursor.execute(query)
        result = cursor.fetchall()
        
        energy_flow_df = pd.read_csv(ast.literal_eval(result[0][9])[0])
        force_plate_df = pd.read_csv(ast.literal_eval(result[0][10])[0])
        forces_moments_df = pd.read_csv(ast.literal_eval(result[0][11])[0])
        joint_angles_df = pd.read_csv(ast.literal_eval(result[0][12])[0])
        joint_velos_df = pd.read_csv(ast.literal_eval(result[0][13])[0])
        landmarks_df = pd.read_csv(ast.literal_eval(result[0][14])[0])
        poi_metrics_df = pd.read_csv(ast.literal_eval(result[0][15])[0])

        dfs_list: List[pd.DataFrame] = [energy_flow_df, force_plate_df, forces_moments_df, joint_angles_df, joint_velos_df, landmarks_df, poi_metrics_df]

        # Build the dictionary using each row
        for row in result:
            build_dict(row, results_dict, dfs_list)
    except sqlite3.Error as e:
        print(f"SQLite error: {e}")
    finally:
        conn.close()
    return results_dict

def find_front_knee_raise_peak(c3d_df: pd.DataFrame, p_throws: str, sample_rate: int = 1080, downsample_factor: int = 3, heel_height_threshold: float = 0.1) -> tuple:
    """
    Finds the peak of the front knee raise in the DataFrame and the frame where the front heel velocity in the z direction 
    begins to go up for 5 consecutive frames.

    Args:
        c3d_df (pd.DataFrame): DataFrame containing the front knee raise data.
        p_throws (str): 'R' for right-handed thrower, 'L' for left-handed thrower.
        sample_rate (int): Original sample rate of the data in Hz (frames per second).
        downsample_factor (int): Factor by which to downsample the data before calculating velocity.
        heel_height_threshold (float): Maximum allowable difference in height between the front and back heels to consider the trial.

    Returns:
        tuple: Maximum height of the average height of front knee raise, its index, the frame where the front heel velocity 
               in the z direction begins to go up for 5 consecutive frames, and the difference in frames from heel lift 
               to knee max height. Returns None for all values if the initial heel heights differ significantly.
    """

    # Select knee and heel data based on throwing side
    if p_throws == 'R':
        front_out_knee_z = c3d_df.filter(like='LKNE_z').iloc[:, 0]
        front_in_knee_z = c3d_df.filter(like='LMKNE_z').iloc[:, 0]
        front_heel_z = c3d_df.filter(like='LHEE_z').iloc[:, 0]
        back_heel_z = c3d_df.filter(like='RHEE_z').iloc[:, 0]
    else:
        front_out_knee_z = c3d_df.filter(like='RKNE_z').iloc[:, 0]
        front_in_knee_z = c3d_df.filter(like='RMKNE_z').iloc[:, 0]
        front_heel_z = c3d_df.filter(like='RHEE_z').iloc[:, 0]
        back_heel_z = c3d_df.filter(like='LHEE_z').iloc[:, 0]

    # Check if the initial heights of the front and back heels are similar
    initial_front_heel_height = front_heel_z.iloc[0]
    initial_back_heel_height = back_heel_z.iloc[0]
    height_difference = abs(initial_front_heel_height - initial_back_heel_height)

    if height_difference > heel_height_threshold:
        print(f"Initial heel height difference ({height_difference}) exceeds threshold ({heel_height_threshold}); trial may start too late.")
        return None

    # Calculate the average height of front knee raise
    average_knee_height = (front_out_knee_z + front_in_knee_z) / 2

    # Find the maximum height and its index
    max_height = average_knee_height.max()
    max_height_index = average_knee_height.idxmax()

    # Step 1: Downsample the front heel z data by taking every 3rd point
    downsampled_front_heel_z = front_heel_z[::downsample_factor].reset_index(drop=True)

    # Step 2: Calculate the velocity on downsampled data
    downsampled_time_interval = 1 / (sample_rate / downsample_factor)
    downsampled_front_heel_velocity_z = np.gradient(downsampled_front_heel_z, downsampled_time_interval)

    # Step 3: Upsample the velocity to match the original time resolution
    downsampled_time_points = np.arange(0, len(downsampled_front_heel_velocity_z))
    original_time_points = np.linspace(0, len(downsampled_front_heel_velocity_z) - 1, len(front_heel_z))

    # Interpolate to upsample the velocity data
    interp_func = interp1d(downsampled_time_points, downsampled_front_heel_velocity_z, kind='linear')
    upsampled_front_heel_velocity_z = interp_func(original_time_points)

    # Step 4: Find the frame where the upsampled heel velocity is positive for 5 consecutive frames
    heel_lift_frame = None
    for i in range(len(upsampled_front_heel_velocity_z) - 4):
        if np.all(upsampled_front_heel_velocity_z[i:i+5] > 0.3):
            heel_lift_frame = i  # First frame in the 5-frame sequence
            break

    # Plot the velocity data and the heel lift frame
    fig, ax = plt.subplots()
    ax.plot(upsampled_front_heel_velocity_z)
    ax.axvline(heel_lift_frame, color='k', linestyle='--', label='Heel Lift Frame')
    ax.axvline(max_height_index, color='r', linestyle='--', label='Knee Max Height')
    ax.set_title('Front Heel Z Velocity with Heel Lift Frame')
    ax.legend()
    plt.show()

    # Calculate the difference in frames from heel lift to knee max height
    # frame_difference = max_height_index - heel_lift_frame if heel_lift_frame is not None else None

    return {'knee_max_height': max_height, 'index': max_height_index, 'heel_lift_index': heel_lift_frame}

def calculate_hand_separation(c3d_df: pd.DataFrame, p_throws: str) -> pd.Series:
    """
    Calculates the smoothed distance between RFIN and LFIN over time.

    Args:
        c3d_df (pd.DataFrame): DataFrame containing marker data.
        p_throws (str): 'R' for right-handed thrower, 'L' for left-handed thrower.

    Returns:
        pd.Series: Smoothed distance between RFIN and LFIN over time.
    """
    if p_throws == 'R':
        right_finger_pos = c3d_df.filter(like='RFIN_')
        left_finger_pos = c3d_df.filter(like='LFIN_')
    else:
        left_finger_pos = c3d_df.filter(like='RFIN_')
        right_finger_pos = c3d_df.filter(like='LFIN_')

    # Calculate Euclidean distance between RFIN and LFIN
    distances = np.sqrt(
        (right_finger_pos.iloc[:, 0] - left_finger_pos.iloc[:, 0]) ** 2 +
        (right_finger_pos.iloc[:, 1] - left_finger_pos.iloc[:, 1]) ** 2 +
        (right_finger_pos.iloc[:, 2] - left_finger_pos.iloc[:, 2]) ** 2
    )

    # Smooth the distance signal using a rolling mean
    smoothed_distances = distances.rolling(window=5, min_periods=1).mean()
    return smoothed_distances

def find_hand_separation(smoothed_distances: pd.Series, threshold: float = 0.02) -> int:
    """
    Identifies the frame where hand separation occurs based on the smoothed distances.

    Args:
        smoothed_distances (pd.Series): Smoothed distances between RFIN and LFIN.
        threshold (float): Threshold for consistent increase in distance.

    Returns:
        int: Frame number where hand separation occurs. Returns -1 if no separation is detected.
    """
    for i in range(len(smoothed_distances) - 4):
        if np.all(np.diff(smoothed_distances[i:i + 5]) > threshold):
            return i
    return -1

def process_and_visualize_hand_separation(c3d_df: pd.DataFrame, p_throws: str, sample_rate: int = 1080):
    """
    Master function to process and visualize hand separation data.

    Args:
        c3d_df (pd.DataFrame): DataFrame containing marker data.
        p_throws (str): 'R' for right-handed thrower, 'L' for left-handed thrower.
        sample_rate (int): Sample rate of the data in Hz (frames per second).
    """
    # Step 1: Calculate smoothed hand separation distances
    smoothed_distances = calculate_hand_separation(c3d_df, p_throws)

    # Step 2: Find the frame of hand separation
    hand_separation_frame = find_hand_separation(smoothed_distances)

    # Step 3: Create the interactive visualization
    plt_funcs.interactive_hand_separation_plot(c3d_df, p_throws, sample_rate)

    # Optional: Return data for further analysis if needed
    return {
        "smoothed_distances": smoothed_distances,
        "hand_separation_frame": hand_separation_frame
    }