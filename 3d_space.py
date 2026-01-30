import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
from matplotlib.animation import FuncAnimation



# Grid generation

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
        ax.scatter(self.X.flatten(),
                   self.Y.flatten(),
                   self.Z.flatten(),
                   s=5, alpha=0.2)



# Robot Simulation + Mission Validation

class RobotSimulation3D:
    def __init__(self, ax, wp1, wp2, safety_radius=0.8, dt=0.05):
        self.ax = ax
        self.SAFETY_RADIUS = safety_radius
        self.DT = dt

        self.traj1 = self.interpolate(wp1)
        self.traj2 = self.interpolate(wp2)
        self.frames = min(len(self.traj1), len(self.traj2))

        self.time = np.arange(self.frames) * self.DT

        self.prev_p1 = None
        self.prev_p2 = None
        self.collision_detected = False

        self._init_plot()

    # -----------------------------
    # Trajectory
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
        self.path1, = self.ax.plot([], [], [], 'r-', label="Robot 1")
        self.path2, = self.ax.plot([], [], [], 'g-', label="Robot 2")

        self.robot1, = self.ax.plot([], [], [], 'ro')
        self.robot2, = self.ax.plot([], [], [], 'go')

        self.sphere1 = None
        self.sphere2 = None

    # -----------------------------
    # Geometry helpers
    # -----------------------------
    def distance(self, p1, p2):
        return np.linalg.norm(p1 - p2)

    def velocity(self, p, prev):
        return (p - prev) / self.DT

    def draw_sphere(self, c, r, color):
        u, v = np.mgrid[0:2*np.pi:16j, 0:np.pi:8j]
        x = c[0] + r*np.cos(u)*np.sin(v)
        y = c[1] + r*np.sin(u)*np.sin(v)
        z = c[2] + r*np.cos(v)
        return self.ax.plot_surface(x, y, z, alpha=0.25, color=color)

   
    # SPATIAL CHECK
   
    def spatial_check(self):
        conflicts = []
        for i in range(self.frames):
            d = self.distance(self.traj1[i], self.traj2[i])
            if d <= 2 * self.SAFETY_RADIUS:
                conflicts.append(i)
        return conflicts


    # TEMPORAL CHECK

    def temporal_check(self, idx, time_tolerance=0.2):
        return abs(self.time[idx] - self.time[idx]) <= time_tolerance


    # CONFLICT EXPLANATION

    def explain_conflict(self, idx):
        p1 = self.traj1[idx]
        p2 = self.traj2[idx]
        loc = 0.5 * (p1 + p2)

        return {
            "time": self.time[idx],
            "location": loc,
            "distance": self.distance(p1, p2),
            "robots": ["Robot 1", "Robot 2"]
        }

    
    # QUERY INTERFACE
 
    def query_mission(self):
        spatial_hits = self.spatial_check()
        conflicts = []

        for idx in spatial_hits:
            if self.temporal_check(idx):
                conflicts.append(self.explain_conflict(idx))

        if conflicts:
            return {"status": "conflict detected", "conflicts": conflicts}
        else:
            return {"status": "clear", "conflicts": []}

    
    # ANIMATION UPDATE
    
    def update(self, frame):
        p1 = self.traj1[frame]
        p2 = self.traj2[frame]

        self.path1.set_data(self.traj1[:frame, 0], self.traj1[:frame, 1])
        self.path1.set_3d_properties(self.traj1[:frame, 2])

        self.path2.set_data(self.traj2[:frame, 0], self.traj2[:frame, 1])
        self.path2.set_3d_properties(self.traj2[:frame, 2])

        self.robot1.set_data([p1[0]], [p1[1]])
        self.robot1.set_3d_properties([p1[2]])

        self.robot2.set_data([p2[0]], [p2[1]])
        self.robot2.set_3d_properties([p2[2]])

        if self.sphere1: self.sphere1.remove()
        if self.sphere2: self.sphere2.remove()

        self.sphere1 = self.draw_sphere(p1, self.SAFETY_RADIUS, 'cyan')
        self.sphere2 = self.draw_sphere(p2, self.SAFETY_RADIUS, 'yellow')

        if not self.collision_detected:
            result = self.query_mission()
            if result["status"] == "conflict detected":
                self.collision_detected = True
                c = result["conflicts"][0]
                print("\n🚨 CONFLICT DETECTED 🚨")
                print(f"Time     : {c['time']:.2f}s")
                print(f"Location : {c['location']}")
                print(f"Distance : {c['distance']:.2f}")

                self.ax.scatter(*c["location"], c='red', s=150, marker='X')

        return self.path1, self.path2, self.robot1, self.robot2

    def run(self):
        self.anim = FuncAnimation(
            plt.gcf(), self.update,
            frames=self.frames,
            interval=50,
            blit=False
        )
        return self.anim



# MAIN

if __name__ == "__main__":
    fig = plt.figure()
    ax = fig.add_subplot(111, projection='3d')

    Grid3D().draw(ax)

    wp1 = np.array([[1,1,1],[3,2,2],[5,4,3],[7,6,5],[9,8,7]])
    wp2 = np.array([[9,1,7],[7,3,5],[5,4,3],[3,6,2],[1,8,1]])

    sim = RobotSimulation3D(ax, wp1, wp2)

    ax.set_xlim(0,10)
    ax.set_ylim(0,10)
    ax.set_zlim(0,10)
    ax.set_xlabel("X")
    ax.set_ylabel("Y")
    ax.set_zlabel("Z")
    ax.legend()

    anim = sim.run()
    plt.show()
