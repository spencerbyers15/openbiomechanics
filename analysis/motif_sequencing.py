# SYSTEM IMPORTS 
import argparse as ap
from typing import Dict, List, Set, Tuple, Iterable, Callable
import pandas as pd
from collections import defaultdict
import sqlite3
import time
import numpy as np
import matplotlib.pyplot as plt
import os
import sys
import json
from natsort import natsorted
from pathlib import Path
from inspect import getmembers, isfunction
import inspect
from pprint import pprint

# PYTHON PROJECT IMPORTS

cd: str = os.path.abspath(os.path.dirname(__file__))
for d in [cd, os.path.join(cd, "..")]:
    if d not in sys.path:
        sys.path.append(d)

from sprocs import sprocs
import utils.utils as utils
import plotting.plotting_functions as plt_funcs

"""
Pitchers have heirarchal goals that sometimes align and other times conflict with one another.

1. Throw with velocity using the least amount of effort
2. Give pitches unexpected shapes (using spin, arm slot, seams, etc.)
3. Create deception with delivery, making it difficult for batters to pick up the ball
4. General ability to locate pitches (conflicts with 1 and 2, potentially 3)
5. Minimize injury risk (conflicts with 1, potentially 2)
6. Get as many outs as possible (conflicts with 1 and 5)

Basically, their goal is to get batters out, and depending on their role get the most batters out they can while staying healthy. 
It is pretty clear from research and intution that the best way to get batters out is to throw the ball with high velocity,
therefore making the sensorimotor task of hitting the ball more difficult. Additionally, making the ball move in unexpected ways
based on the batter's expectations makes a pitch more difficult for a batter to hit. The synergy between pitch movement profiles
also can be beneficial for getting batters out, making their task of squarely hitting the ball more difficult, and potentially 
even making swing decisions more difficult. Finally, the ability to locate pitches around target locations is important for 
sequencing pitches together, and keeping batters from being able to shrink their decision space. 

In this project I have access to the open-source biomechanics dataset generously provided by Driveline's openbiomechanics project. 
This dataset contains kinematic and kinetic data for a variety of pitches thrown by pitchers across a variety of levels. 
Their previous work that has been provided with the datasets has calculated a number of metrics that are useful for understanding
how pitchers generate velocity (e.g. hip-shoulder separation, peak shoulder rotation velocity, etc.).

I'm interested in studying the sequences of movement motifs throughout a pitcher's delivery, and how reliable that sequence is across 
pitches intra-pitcher and inter-pitcher. Some keypoints in a delivery that can be binarized into point events and sequenced in time are:

These points all have to be aligned to some other point in the delivery, and the first point they will align to is the front foot lifting off the ground.

(1) Knee lift to peak, (2) hands separation, (3) beginning of forward movement down mound, (4) arm cocking in backswing, (5) peak shoulder rotation,
(6) pelvis first rotating open, (7) front foot ground contact, (8) torso first rotating open, (9) full weight on front foot, (10) ball release (and more)

I'm interested in understanding how these point events are sequenced in time, and how that sequence is related to the pitch outcome.
"""

def main():

    db_path: str = r"D:\baseball_projects\openbiomechanics\baseball_pitching\data\openbiomechanics_pitching_database.db"

    sessions = ['*']
    pitcher_ids = ['*']

    query = sprocs.get_all_pitches_by_pitcher(pitcher_ids, sessions)
                                                                                                
    query_dict = utils.execute_query(db_path, query)

    results_dict = defaultdict(list)
    
    for pid, pitcher_pitch_list in query_dict.items():

        print(pid)

        for pitch in pitcher_pitch_list:

            # Unpack row values
            
            height, weight, p_throws, level, pitch_num, pitch_type, pitch_speed, c3d_df, energy_flow_df, force_plate_df, forces_moments_df, joint_angles_df, joint_velos_df, landmarks_df, poi_metrics_df = tuple(pitch)

            knee_height_dict = utils.find_front_knee_raise_peak(c3d_df, p_throws)
            hand_sep_dict = utils.process_and_visualize_hand_separation(c3d_df, p_throws=p_throws)

            if knee_height_dict is not None:
                
                # Calculate the rest of the point events relative to this point 

                ######## START HERE #########
                
                
                # center_grav_down_dict = utils.find_center_grav_down_idx(c3d_df, p_throws)
                # arm_back_swing_dict = utils.find_arm_back_swing_idx(c3d_df, p_throws)
                # peak_shoulder_rot_dict = utils.find_peak_shoulder_rot_idx(c3d_df, p_throws)
                # pelvis_open_dict = utils.find_pelvis_open_idx(c3d_df, p_throws)
                # front_foot_contact_dict = utils.find_front_foot_contact_idx(c3d_df, p_throws)
                # torso_open_dict = utils.find_torso_open_idx(c3d_df, p_throws)
                # full_weight_front_foot_dict = utils.find_full_weight_front_foot_idx(c3d_df, p_throws)
                # ball_release_dict = utils.find_ball_release_idx(c3d_df, p_throws)





                results_dict[pid].append(knee_height_dict)


        # if len(results_dict[pid]) > 0:
            # plt_funcs.plot_knee_height_and_frame(results_dict[pid])





if __name__ == "__main__":
    main()
