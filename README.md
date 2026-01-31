🛸 Drone Conflict Detection & Resolution Simulation (3D)

This project simulates multiple drones navigating 3D space, detects spatial–temporal conflicts, and resolves them using a priority-based temporal separation strategy.
It also provides 3D visualization of trajectories, safety buffers, and conflict points.

📌 Features

3D grid-based environment

Waypoint-based drone missions

Spatial conflict detection using safety radius

Temporal overlap validation

Priority-based conflict resolution (pause/yield)

Real-time 3D animation with conflict highlighting

Extensible design (ROS2-friendly architecture)

🧱 Project Structure
drone-conflict-sim/
├── 3d_space.py        # Main simulation script
├── README.md          # Project documentation
└── requirements.txt   # Python dependencies (optional)

⚙️ Requirements

Python 3.8+

pip

Required Python Libraries
pip install numpy matplotlib


(Optional but recommended)

pip install scipy

🚀 How to Run the Simulation
1️⃣ Clone the Repository
git clone https://github.com/<your-username>/drone-conflict-sim.git
cd drone-conflict-sim

2️⃣ Run the Simulation Script
python3 3d_space.py


or (if Python 3 is default)

python 3d_space.py


🛠 Configuration Options
Waypoints

Edit these in 3d_space.py:

wp1 = np.array([[1,1,1],[3,2,2],[5,4,3],[7,6,5],[9,8,7]])
wp2 = np.array([[9,1,7],[7,3,5],[5,4,3],[3,6,2],[1,8,1]])

Safety Radius
RobotSimulation3D(ax, wp1, wp2, safety_radius=0.8)

Pause Duration (Conflict Resolution)
self.PAUSE_STEPS = int(0.5 / self.DT)  # seconds