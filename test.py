import numpy as np

# =====================================================
# Utility functions
# =====================================================

def interpolate_trajectory(waypoints, steps_per_segment=20):
    """
    Converts waypoints into a time-sampled trajectory
    """
    traj = []
    for i in range(len(waypoints) - 1):
        for t in np.linspace(0, 1, steps_per_segment):
            traj.append((1 - t) * waypoints[i] + t * waypoints[i + 1])
    return np.array(traj)


def euclidean_distance(p1, p2):
    return np.linalg.norm(p1 - p2)

# spatial check

def spatial_check(primary_traj, other_traj, safety_radius):
    """
    Check if trajectories violate minimum distance
    """
    conflicts = []

    frames = min(len(primary_traj), len(other_traj))
    for i in range(frames):
        d = euclidean_distance(primary_traj[i], other_traj[i])
        if d < safety_radius:
            conflicts.append({
                "frame": i,
                "distance": d,
                "location": 0.5 * (primary_traj[i] + other_traj[i])
            })

    return conflicts

# temporal check
def temporal_check(conflicts, dt):
    """
    Convert frame-based conflicts into time-based conflicts
    """
    for c in conflicts:
        c["time"] = c["frame"] * dt
    return conflicts

# conflict explanation

def explain_conflicts(conflicts, other_drone_id):
    """
    Human-readable explanation
    """
    explanations = []
    for c in conflicts:
        explanations.append({
            "time": round(c["time"], 3),
            "location": np.round(c["location"], 3).tolist(),
            "conflicting_drone": other_drone_id
        })
    return explanations



# Query Interface (Main API)


def validate_mission(
    primary_waypoints,
    other_missions,
    safety_radius=1.0,
    dt=0.1
):
    """
    Validate primary mission against other drones
    """

    primary_traj = interpolate_trajectory(primary_waypoints)
    conflict_report = []

    for drone_id, wp in enumerate(other_missions, start=1):
        other_traj = interpolate_trajectory(wp)

        spatial_conflicts = spatial_check(
            primary_traj, other_traj, safety_radius
        )

        if spatial_conflicts:
            temporal_conflicts = temporal_check(spatial_conflicts, dt)
            explanations = explain_conflicts(
                temporal_conflicts, f"Drone_{drone_id}"
            )
            conflict_report.extend(explanations)

    if conflict_report:
        return {
            "status": "CONFLICT DETECTED",
            "conflicts": conflict_report
        }
    else:
        return {
            "status": "CLEAR",
            "conflicts": []
        }


# =====================================================
# TEST CASES
# =====================================================

def test_conflict_free():
    primary = np.array([
        [0, 0, 0],
        [5, 0, 0],
        [10, 0, 0]
    ])

    other = np.array([
        [0, 5, 0],
        [5, 5, 0],
        [10, 5, 0]
    ])

    result = validate_mission(
        primary,
        [other],
        safety_radius=1.0
    )

    print("\n=== TEST: Conflict Free ===")
    print(result)


def test_conflict_detected():
    primary = np.array([
        [0, 0, 0],
        [5, 5, 0],
        [10, 10, 0]
    ])

    other = np.array([
        [10, 0, 0],
        [5, 5, 0],
        [0, 10, 0]
    ])

    result = validate_mission(
        primary,
        [other],
        safety_radius=1.5
    )

    print("\n=== TEST: Conflict Detected ===")
    for c in result["conflicts"]:
        print(
            f"Time: {c['time']}s | "
            f"Location: {c['location']} | "
            f"Drone: {c['conflicting_drone']}"
        )


# =====================================================
# Run Tests
# =====================================================

if __name__ == "__main__":
    test_conflict_free()
    test_conflict_detected()
