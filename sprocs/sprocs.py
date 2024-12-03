# Python imports
from typing import Dict
from collections import defaultdict
import sqlite3
from typing import List, Any


def get_all_pitches_by_pitcher(pitcher_ids: List[str],
                               sessions: List[str] = None
                               ) -> str:
    """
    Generates a SQL query to retrieve all pitches by specified pitchers and sessions.
    
    Args:
        pitcher_ids (List[str]): List of pitcher IDs to filter by. If empty or contains '*', returns all pitchers.
        sessions (List[str], optional): List of session IDs to filter by. If empty or contains '*', returns all sessions.

    Returns:
        str: A SQL query string to fetch pitch data for the given pitcher IDs and sessions.
    """

    # Handle default case for sessions
    sessions = sessions or []

    # Create SQL conditions for pitcher IDs and sessions
    if not pitcher_ids or (len(pitcher_ids) == 1 and pitcher_ids[0] == "*"):
        pitcher_id_eq_string = "True"
    else:
        pitcher_id_eq_string = " OR ".join([f"pitch.pitcher_id = '{pid}'" for pid in pitcher_ids])

    if not sessions or (len(sessions) == 1 and sessions[0] == "*"):
        sessions_eq_string = "True"
    else:
        sessions_eq_string = " OR ".join([f"pitch.session = '{session}'" for session in sessions])

    # Construct SQL query with the join condition
    q = f"""
    SELECT 
        pitcher.id, 
        pitcher.weight, 
        pitcher.height, 
        pitcher.p_throws, 
        pitcher.level, 
        pitch.pitch_num, 
        pitch.pitch_type,
        pitch.pitch_speed,
        pitch.full_c3d,
        pitch.energy_flow,
        pitch.force_plate,
        pitch.forces_moments, 
        pitch.joint_angles, 
        pitch.joint_velos, 
        pitch.landmarks,
        pitch.poi_metrics
        
    FROM 
        pitch
    JOIN
        pitcher ON pitch.pitcher_id = pitcher.id
    WHERE 
        ({pitcher_id_eq_string})
        AND ({sessions_eq_string})
    """
    print(q)
    return q    

