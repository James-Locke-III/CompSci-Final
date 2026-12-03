from drafter import *
from dataclasses import dataclass
import matplotlib.pyplot as plt
import math

@dataclass
class TrajectoryPoint:
    """Second Dataclass: Represents a single calculated point along the projectile path."""
    time_step: float
    x_pos: float
    y_pos: float
    velocity_x: float
    velocity_y: float

@dataclass
class State:
    """The current state of the 2D Projectile Motion Simulator application."""
    initial_velocity: float
    launch_angle: float
    gravity: float
    current_time: float
    current_x: float
    current_y: float
    is_running: bool
    trajectory_data: list[TrajectoryPoint]
    status_message: PageContent

def error_text(message: str) -> PageContent:
    """Returns red, slightly larger, bold error text."""
    text = change_color(message, "red")
    text = update_style(text, "font-size", "1.2em")
    return bold(text)

def calculate_step(velocity: float, angle: float, gravity: float, t: float) -> TrajectoryPoint:
    """Calculates position and velocity components at time t."""
    rad = math.radians(angle)
    v0x = velocity * math.cos(rad)
    v0y = velocity * math.sin(rad)
    
    x = v0x * t
    y = (v0y * t) - (0.5 * gravity * (t ** 2))
    vx = v0x
    vy = v0y - (gravity * t)
    
    return TrajectoryPoint(
        time_step=round(t, 2),
        x_pos=round(x, 2),
        y_pos=round(max(0.0, y), 2),
        velocity_x=round(vx, 2),
        velocity_y=round(vy, 2)
    )

def build_arch_plot(state: State) -> MatPlotLibPlot:
    """Generates a matplotlib parabolic arch showing the full flight path, peak height marker, and points."""
    plt.figure(figsize=(6, 4))
    
    if state.trajectory_data:
        traveled_x = [pt.x_pos for pt in state.trajectory_data]
        traveled_y = [pt.y_pos for pt in state.trajectory_data]
        
        # Find the peak height point from the trajectory data
        peak_point = max(state.trajectory_data, key=lambda p: p.y_pos)
        
        # Plot the complete path
        plt.plot(traveled_x, traveled_y, marker="o", markersize=3, linestyle="-", color="royalblue", label="Full Trajectory Path")
        plt.plot([traveled_x[0]], [traveled_y[0]], marker="o", markersize=8, color="green", label="Launch Point")
        
        # Highlight and annotate Max Height peak
        plt.plot([peak_point.x_pos], [peak_point.y_pos], marker="^", markersize=10, color="darkorange", label=f"Max Height: {peak_point.y_pos}m")
        plt.annotate(f"Peak: {peak_point.y_pos}m", 
                     xy=(peak_point.x_pos, peak_point.y_pos), 
                     xytext=(peak_point.x_pos, peak_point.y_pos + (max(traveled_y) * 0.10 + 1)),
                     ha='center',
                     arrowprops=dict(facecolor='darkorange', shrink=0.05, width=1, headwidth=6))
        
        plt.plot([traveled_x[-1]], [traveled_y[-1]], marker="o", markersize=8, color="crimson", label="Impact Point")
    
    plt.title(f"Projectile Arch (g={state.gravity} m/s², v0={state.initial_velocity}, θ={state.launch_angle}°)")
    plt.xlabel("Horizontal Distance X (m)")
    plt.ylabel("Vertical Height Y (m)")
    plt.ylim(bottom=0)
    plt.xlim(left=0)
    plt.grid(True, linestyle=":", alpha=0.7)
    plt.legend(loc="upper right", fontsize="small")
    plt.tight_layout()
    
    return MatPlotLibPlot()

# ==========================================
# ROUTES & PAGES (Minimum 7 Routes)
# ==========================================

@route
def index(state: State) -> Page:
    """Route 1 / Page 1: Setup page with velocity, angle, and gravity selector inputs."""
    return Page(
        state,
        [
            Header("2D Projectile Simulator - Setup"),
            state.status_message,
            "Initial Velocity (m/s):",
            TextBox("velocity_input", str(state.initial_velocity)),
            "Launch Angle (degrees):",
            TextBox("angle_input", str(state.launch_angle)),
            "Select Gravity Environment:",
            SelectBox("gravity_preset", ["Earth (9.81 m/s²)", "Moon (1.62 m/s²)", "Mars (3.71 m/s²)"]),
            Button("Run Full Simulation", "start_simulation"),
        ]
    )

@route
def start_simulation(state: State, velocity_input: str, angle_input: str, gravity_preset: str) -> Page:
    """Route 2: Validates inputs, sets gravity based on preset, and computes full simulation."""
    try:
        v = float(velocity_input)
        a = float(angle_input)
        
        # If Statement 1: Input validation range check
        if v <= 0 or a < 0 or a > 90:
            state.status_message = error_text(
                "Error: Velocity must be > 0 and angle between 0 and 90."
            )
            return index(state)
            
        state.initial_velocity = v
        state.launch_angle = a
        
        # Determine gravity from SelectBox choice
        if "Moon" in gravity_preset:
            state.gravity = 1.62
        elif "Mars" in gravity_preset:
            state.gravity = 3.71
        else:
            state.gravity = 9.81
            
        state.trajectory_data = []
        
        # Compute full trajectory until ground impact (y <= 0)
        t = 0.0
        time_step = 0.2
        while True:
            point = calculate_step(v, a, state.gravity, t)
            state.trajectory_data.append(point)
            
            # If Statement 2: Check for ground impact to stop loop
            if point.y_pos <= 0.0 and t > 0:
                break
            t += time_step
            
            # If Statement 3: Safety break for extreme values
            if t > 300.0:
                break
                
        state.current_time = round(t, 2)
        state.current_x = state.trajectory_data[-1].x_pos
        state.current_y = state.trajectory_data[-1].y_pos
        state.is_running = False
        state.status_message = f"Simulation computed successfully using {gravity_preset}!"
        
        return trajectory_page(state)
    except ValueError:
        state.status_message = error_text("Error: Please enter valid numbers.")
        return index(state)

@route
def trajectory_page(state: State) -> Page:
    """Route 3 / Page 2: Renders the visual arch screen with max height callout."""
    arch_graph = build_arch_plot(state)
    max_h = max([p.y_pos for p in state.trajectory_data]) if state.trajectory_data else 0.0
    
    return Page(
        state,
        [
            Header("Complete Trajectory Motion Arch"),
            state.status_message,
            f"Peak Height: {max_h}m | Flight Time: {state.current_time}s | Max Range: {state.current_x}m",
            arch_graph,
            Button("View Dashboard Summary", "simulator_page"),
            Button("View Point History", "history_page"),
            Button("View Flight Analysis", "analysis_page"),
            Button("New Simulation", "reset_simulation"),
        ]
    )

@route
def simulator_page(state: State) -> Page:
    """Route 4 / Page 3: Dashboard overview of simulation stats."""
    max_h = max([p.y_pos for p in state.trajectory_data]) if state.trajectory_data else 0.0
    return Page(
        state,
        [
            Header("2D Projectile Simulator - Dashboard"),
            state.status_message,
            f"Initial Velocity: {state.initial_velocity} m/s",
            f"Launch Angle: {state.launch_angle}°",
            f"Gravity: {state.gravity} m/s²",
            f"Peak Height Reached: {max_h} m",
            f"Total Flight Time: {state.current_time}s",
            f"Final Impact Position: X={state.current_x}m, Y={state.current_y}m",
            Button("View Trajectory Arch", "trajectory_page"),
            Button("View History Log", "history_page"),
            Button("View Flight Analysis", "analysis_page"),
            Button("New Simulation", "reset_simulation"),
        ]
    )

@route
def history_page(state: State) -> Page:
    """Route 5 / Page 4: History log iterating over all trajectory point instances (Required Loop)."""
    content = [
        Header("Trajectory Point History Log"),
        state.status_message,
    ]
    
    # Required Loop: Iterating over list of TrajectoryPoint instances
    log_entries = []
    for pt in state.trajectory_data:
        log_entry = f"Time: {pt.time_step}s | Pos: ({pt.x_pos}m, {pt.y_pos}m) | Vel: ({pt.velocity_x}, {pt.velocity_y})"
        log_entries.append(log_entry)
    
    # BulletedList puts every entry on its own line
    content.append(BulletedList(log_entries))
        
    content.append(Button("Back to Arch View", "trajectory_page"))
    content.append(Button("New Simulation", "reset_simulation"))
    return Page(state, content)

@route
def analysis_page(state: State) -> Page:
    """Route 6 / Page 5: Flight analysis and summary screen."""
    max_h = max([p.y_pos for p in state.trajectory_data]) if state.trajectory_data else 0.0
    total_d = state.trajectory_data[-1].x_pos if state.trajectory_data else 0.0
    
    return Page(
        state,
        [
            Header("Flight Analysis & Summary"),
            state.status_message,
            f"Peak Height: {max_h} meters",
            f"Total Horizontal Distance: {total_d} meters",
            f"Gravity Used: {state.gravity} m/s²",
            Button("Back to Arch View", "trajectory_page"),
            Button("Start Over", "reset_simulation"),
        ]
    )

@route
def reset_simulation(state: State) -> Page:
    """Route 7: Resets simulation state and returns to setup index."""
    state.current_time = 0.0
    state.current_x = 0.0
    state.current_y = 0.0
    state.is_running = False
    state.trajectory_data = []
    state.status_message = "Configure your launch."
    return index(state)

# ==========================================
# SERVER START & TESTS
# ==========================================

initial_test_state = State(50.0, 45.0, 9.81, 0.0, 0.0, 0.0, False, [], "Configure your launch.")

assert_equal(
    index(initial_test_state),
    Page(
        initial_test_state,
        [
            Header("2D Projectile Simulator - Setup"),
            "Configure your launch.",
            "Initial Velocity (m/s):",
            TextBox("velocity_input", "50.0"),
            "Launch Angle (degrees):",
            TextBox("angle_input", "45.0"),
            "Select Gravity Environment:",
            SelectBox("gravity_preset", ["Earth (9.81 m/s²)", "Moon (1.62 m/s²)", "Mars (3.71 m/s²)"]),
            Button("Run Full Simulation", "start_simulation"),
        ]
    )
)

start_server(initial_test_state)
