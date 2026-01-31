import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
from matplotlib.animation import FuncAnimation


# -----------------------------
# Grid generation
# -----------------------------
class Grid3D:
    def __init__(self, size=10, spacing=1.0):
        self.size = size
        self.spacing = spacing
        self.X, self.Y, self.Z = self._create_grid()

    def _create_grid(self):
        x = np.arange(0, self.size, self.spacing)
        y = np.arange(0, self.size, self.spacing)
        z = np.arange(0, self.size, self.spacing)
        return np.meshgrid(x, y, z)

    def draw(self, ax):
        ax.scatter(
            self.X.flatten(),
            self.Y.flatten(),
            self.Z.flatten(),
            s=5, alpha=0.2
        )


# -----------------------------
# Robot Simulation + Validation
# -----------------------------
class RobotSimulation3D:
    def __init__(self, ax, wp1, wp2, safety_radius=0.8, dt=0.05):
        self.ax = ax
        self.SAFETY_RADIUS = safety_radius
        self.DT = dt

        self.traj1 = self.interpolate(wp1)
        self.traj2 = self.interpolate(wp2)
        self.frames = min(len(self.traj1), len(self.traj2))
        self.time = np.arange(self.frames) * self.DT

        # Conflict resolution state
        self.pause_robot2 = False
        self.pause_counter = 0
        self.PAUSE_STEPS = int(0.5 / self.DT)
        self.conflict_detected = False

        self._init_plot()

    # -----------------------------
    # Trajectory interpolation
    # -----------------------------
    def interpolate(self, wp, steps=30):
        traj = []
        for i in range(len(wp) - 1):
            for t in np.linspace(0, 1, steps):
                traj.append((1 - t) * wp[i] + t * wp[i + 1])
        return np.array(traj)

    # -----------------------------
    # Plot elements
    # -----------------------------
    def _init_plot(self):
        self.path1, = self.ax.plot([], [], [], 'r-', label="Robot 1 (High Priority)")
        self.path2, = self.ax.plot([], [], [], 'g-', label="Robot 2 (Yielding)")
        self.robot1, = self.ax.plot([], [], [], 'ro')
        self.robot2, = self.ax.plot([], [], [], 'go')
        self.sphere1 = None
        self.sphere2 = None

    # -----------------------------
    # Geometry helpers
    # -----------------------------
    def distance(self, p1, p2):
        return np.linalg.norm(p1 - p2)

    def draw_sphere(self, c, r, color):
        u, v = np.mgrid[0:2*np.pi:16j, 0:np.pi:8j]
        x = c[0] + r*np.cos(u)*np.sin(v)
        y = c[1] + r*np.sin(u)*np.sin(v)
        z = c[2] + r*np.cos(v)
        return self.ax.plot_surface(x, y, z, alpha=0.25, color=color)

    # =========================================================
    # 🔒 Conflict detection & resolution API (YOUR FUNCTIONS)
    # =========================================================
    
    # Spatial check
    def spatial_check(self, frame_idx):
        p1 = self.traj1[frame_idx]
        p2 = self.traj2[frame_idx]
        return self.distance(p1, p2) <= 2 * self.SAFETY_RADIUS

    # Temporal check
    def temporal_check(self, frame_idx, time_tolerance=0.0):
        t1 = self.time[frame_idx]
        t2 = self.time[frame_idx]
        return abs(t1 - t2) <= time_tolerance

    # Conflict resolution
    def resolve_conflict(self, frame_idx):
        if not self.spatial_check(frame_idx):
            return None

        if not self.temporal_check(frame_idx):
            return None

        # Trigger pause only once
        if not self.conflict_detected:
            self.pause_robot2 = True
            self.pause_counter = 0
            self.conflict_detected = True

            p1 = self.traj1[frame_idx]
            p2 = self.traj2[frame_idx]

            conflict_info = {
                "time": self.time[frame_idx],
                "location": (p1 + p2) / 2,
                "distance": self.distance(p1, p2),
                "priority_robot": "Robot 1",
                "yielding_robot": "Robot 2",
                "resolution": "Robot 2 paused (temporal separation)"
            }

            print("\n🚨 CONFLICT DETECTED 🚨")
            for k, v in conflict_info.items():
                print(f"{k}: {v}")

            self.ax.scatter(*conflict_info["location"],
                            c='red', s=150, marker='X')

            return conflict_info

        return None

    # Mission query
    def query_mission(self, frame_idx):
        conflict = self.resolve_conflict(frame_idx)

        if conflict:
            return {
                "status": "conflict_detected",
                "details": conflict
            }

        return {
            "status": "clear",
            "details": None
        }

    # -----------------------------
    # Animation Update
    # -----------------------------
    def update(self, frame):

        # Query mission status
        self.query_mission(frame)

        # Robot 1 always moves
        p1 = self.traj1[frame]

        # Robot 2 may pause
        if self.pause_robot2:
            p2 = self.traj2[frame - 1] if frame > 0 else self.traj2[0]
            self.pause_counter += 1

            if self.pause_counter >= self.PAUSE_STEPS:
                self.pause_robot2 = False
                self.pause_counter = 0
        else:
            p2 = self.traj2[frame]

        # Update paths
        self.path1.set_data(self.traj1[:frame, 0], self.traj1[:frame, 1])
        self.path1.set_3d_properties(self.traj1[:frame, 2])

        self.path2.set_data(self.traj2[:frame, 0], self.traj2[:frame, 1])
        self.path2.set_3d_properties(self.traj2[:frame, 2])

        # Update robots
        self.robot1.set_data([p1[0]], [p1[1]])
        self.robot1.set_3d_properties([p1[2]])

        self.robot2.set_data([p2[0]], [p2[1]])
        self.robot2.set_3d_properties([p2[2]])

        # Safety spheres
        if self.sphere1:
            self.sphere1.remove()
        if self.sphere2:
            self.sphere2.remove()

        self.sphere1 = self.draw_sphere(p1, self.SAFETY_RADIUS, 'cyan')
        self.sphere2 = self.draw_sphere(p2, self.SAFETY_RADIUS, 'yellow')

        return self.path1, self.path2, self.robot1, self.robot2

    def run(self):
        self.anim = FuncAnimation(
            plt.gcf(),
            self.update,
            frames=self.frames,
            interval=50,
            blit=False
        )
        return self.anim


# -----------------------------
# MAIN
# -----------------------------
if __name__ == "__main__":
    fig = plt.figure()
    ax = fig.add_subplot(111, projection='3d')

    Grid3D().draw(ax)

    wp1 = np.array([[0, 5, 0], [5, 5, 0], [10, 5, 0]])  #np.array([[1,1,1],[3,2,2],[5,4,3],[7,6,5],[9,8,7]]) 
    wp2 = np.array([[0, 0, 0], [5, 0, 0], [10, 0, 0]])  #np.array([[9,1,7],[7,3,5],[5,4,3],[3,6,2],[1,8,1]]) 

    sim = RobotSimulation3D(ax, wp1, wp2)

    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_zlim(0, 10)
    ax.set_xlabel("X")
    ax.set_ylabel("Y")
    ax.set_zlabel("Z")
    ax.legend()

    sim.run()
    plt.show()
