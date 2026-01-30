Setup & Execution Instructions
1. Prerequisites

Make sure your system has the following installed:

Python: 3.8 or higher

pip (Python package manager)

A system with GUI support (required for Matplotlib animations)

Check versions:

python3 --version
pip3 --version

2. Required Python Libraries

Install the required dependencies using pip:

pip3 install numpy matplotlib


⚠️ If you are using a virtual environment (recommended), activate it before installing.

3. File Structure

Ensure your project directory looks like this:

drone-conflict-simulation/
├── 3d_space.py
├── README.md
└── Reflection_and_Justification_Drone_Conflict_System.pdf

4. Running the Simulation

Navigate to the project directory:

cd drone-conflict-simulation


Run the script:

python3 3d_space.py

5. What Happens When You Run It

A 3D grid space is rendered

Two drones move along predefined waypoint trajectories

Safety spheres around each drone visualize minimum separation distance

Spatial + temporal conflict checks are evaluated in real time

If a conflict occurs:

The collision location is marked ❌

Time, distance, and involved drones are printed to the terminal

Example console output:

🚨 CONFLICT DETECTED 🚨
Time     : 3.25s
Location : [5. 4. 3.]
Distance : 0.62

6. Stopping the Simulation

Close the Matplotlib window OR

Press Ctrl + C in the terminal

7. Modifying Missions

You can change drone missions by editing the waypoint arrays in 3d_space.py:

wp1 = np.array([[1,1,1],[3,2,2],[5,4,3],[7,6,5],[9,8,7]])
wp2 = np.array([[9,1,7],[7,3,5],[5,4,3],[3,6,2],[1,8,1]])


Each waypoint is:

[x, y, z]

8. Common Issues & Fixes

Animation warning

Animation was deleted without rendering anything


✔ Already handled by assigning animation to anim

Matplotlib version issues

pip3 install --upgrade matplotlib

