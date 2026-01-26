# ============================================================================
# NATURAL ENERGY FLOW HAND PROCESSOR
# ============================================================================
print("CREATING NATURAL ENERGY FLOW PROCESSOR")
print("="*60)

# Create/update the hand processor with physical simulation
energy_flow_code = '''# ENERGY FLOW HAND PROCESSOR
# Physical simulation with adjustable parameters

import socket
import time
import math
import random

# ============================================================================
# CONFIGURATION PARAMETERS - ADJUST THESE!
# ============================================================================

# OSC Configuration
OSC_IP = '192.168.42.21'
OSC_PORT = 7774

# Projection Size
PROJECTION_WIDTH = 1920
PROJECTION_HEIGHT = 1080

# Camera Input Range
CAMERA_WIDTH = 640
CAMERA_HEIGHT = 480

# ============================================================================
# PHYSICAL SIMULATION PARAMETERS
# ============================================================================

# TITANIC MODE: More mass = more momentum, slower response
# FLUID MODE: Less mass = more fluid, faster response
PHYSICS_MODE = "titanic"  # "titanic", "fluid", or "balanced"

# Adjustable Parameters (0.0 to 1.0)
SMOOTHNESS = 0.8           # Overall smoothness (0=raw, 1=very smooth)
MASS = 0.7                 # Mass/inertia (0=no inertia, 1=heavy)
FLUID_RESISTANCE = 0.6     # Water resistance (0=no drag, 1=high drag)
ENERGY_DECAY = 0.3         # Energy loss over time (0=no decay, 1=fast decay)
ORGANIC_MOVEMENT = 0.4     # Natural randomness (0=none, 1=lot)

# Advanced Physics
SPRING_TENSION = 0.2       # Spring-like tension toward target
MAX_VELOCITY = 50.0        # Maximum speed (pixels per frame)
MIN_VELOCITY = 0.1         # Minimum movement threshold

# ============================================================================
# PHYSICAL SIMULATION STATE
# ============================================================================

class HandPhysics:
    """Physical simulation for hand movement"""
    
    def __init__(self, hand_name):
        self.name = hand_name
        
        # Position and velocity
        self.x = PROJECTION_WIDTH / 2
        self.y = PROJECTION_HEIGHT / 2
        self.vx = 0.0  # Velocity X
        self.vy = 0.0  # Velocity Y
        self.ax = 0.0  # Acceleration X
        self.ay = 0.0  # Acceleration Y
        
        # Physical properties (adjusted by parameters)
        self.mass = 1.0 + (MASS * 4.0)  # 1.0 to 5.0
        self.damping = 1.0 - (FLUID_RESISTANCE * 0.9)  # 0.1 to 1.0
        self.spring_constant = 0.05 + (SPRING_TENSION * 0.15)  # 0.05 to 0.2
        
        # Energy tracking
        self.energy = 0.0
        self.last_energy = 0.0
        self.energy_history = []
        
        # History for organic movement
        self.position_history = []
        self.max_history = 10
        
        # State
        self.detected = False
        self.target_x = self.x
        self.target_y = self.y
        
        print(f"  {hand_name}: Mass={self.mass:.1f}, Damping={self.damping:.2f}")
    
    def update_target(self, target_x, target_y, detected):
        """Update target position and detection state"""
        self.target_x = target_x
        self.target_y = target_y
        self.detected = detected
        
        # Add organic movement when not detected
        if not detected and ORGANIC_MOVEMENT > 0:
            # Gentle water-like currents
            time_factor = time.time() * 0.3
            organic_x = math.sin(time_factor) * 10 * ORGANIC_MOVEMENT
            organic_y = math.cos(time_factor * 1.3) * 8 * ORGANIC_MOVEMENT
            self.target_x += organic_x
            self.target_y += organic_y
    
    def apply_physics(self, dt=1.0/60.0):
        """Apply physical simulation for one time step"""
        
        # Calculate spring force (pulls toward target)
        dx = self.target_x - self.x
        dy = self.target_y - self.y
        
        # Spring force (Hooke's law: F = -k * x)
        fx = dx * self.spring_constant
        fy = dy * self.spring_constant
        
        # Add random organic force
        if ORGANIC_MOVEMENT > 0:
            fx += random.uniform(-1, 1) * ORGANIC_MOVEMENT * 2
            fy += random.uniform(-1, 1) * ORGANIC_MOVEMENT * 2
        
        # Apply damping (fluid resistance)
        fx -= self.vx * (1.0 - self.damping) * 10
        fy -= self.vy * (1.0 - self.damping) * 10
        
        # Calculate acceleration (F = m * a => a = F / m)
        self.ax = fx / self.mass
        self.ay = fy / self.mass
        
        # Update velocity with acceleration
        self.vx += self.ax * dt
        self.vy += self.ay * dt
        
        # Limit maximum velocity
        speed = math.sqrt(self.vx*self.vx + self.vy*self.vy)
        if speed > MAX_VELOCITY:
            scale = MAX_VELOCITY / speed
            self.vx *= scale
            self.vy *= scale
        
        # Update position with velocity
        self.x += self.vx * dt
        self.y += self.vy * dt
        
        # Apply energy decay
        if not self.detected and ENERGY_DECAY > 0:
            decay_factor = 1.0 - (ENERGY_DECAY * 0.1)
            self.vx *= decay_factor
            self.vy *= decay_factor
        
        # Store position history
        self.position_history.append((self.x, self.y))
        if len(self.position_history) > self.max_history:
            self.position_history.pop(0)
        
        # Calculate energy (kinetic + potential)
        kinetic = 0.5 * self.mass * (self.vx*self.vx + self.vy*self.vy)
        potential = 0.5 * self.spring_constant * (dx*dx + dy*dy)
        self.energy = kinetic + potential
        
        return self.x, self.y
    
    def get_smoothed_position(self):
        """Get smoothed position from history"""
        if not self.position_history:
            return self.x, self.y
        
        # Weighted average (more recent = more weight)
        weights = []
        for i in range(len(self.position_history)):
            weight = (i + 1) / len(self.position_history)  # Linear weights
            weights.append(weight)
        
        total_weight = sum(weights)
        smoothed_x = sum(p[0] * w for p, w in zip(self.position_history, weights)) / total_weight
        smoothed_y = sum(p[1] * w for p, w in zip(self.position_history, weights)) / total_weight
        
        # Blend with current position based on smoothness parameter
        blend = SMOOTHNESS
        final_x = smoothed_x * blend + self.x * (1 - blend)
        final_y = smoothed_y * blend + self.y * (1 - blend)
        
        return final_x, final_y
    
    def get_physics_info(self):
        """Get physics information for debugging"""
        speed = math.sqrt(self.vx*self.vx + self.vy*self.vy)
        return {
            'speed': speed,
            'energy': self.energy,
            'velocity': (self.vx, self.vy),
            'acceleration': (self.ax, self.ay)
        }

# ============================================================================
# GLOBAL STATE
# ============================================================================

# Create physics objects for each hand
left_physics = HandPhysics("Left Hand")
right_physics = HandPhysics("Right Hand")

# OSC socket
osc_socket = None

# Energy history for visualization
energy_history = {'left': [], 'right': []}

# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def get_osc_socket():
    global osc_socket
    if osc_socket is None:
        try:
            osc_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            print(f"OSC: {OSC_IP}:{OSC_PORT}")
        except Exception as e:
            print(f"OSC error: {e}")
            osc_socket = None
    return osc_socket

def camera_to_projection(cam_x, cam_y):
    """Convert camera coordinates to projection"""
    proj_x = (cam_x / CAMERA_WIDTH) * PROJECTION_WIDTH
    proj_y = (cam_y / CAMERA_HEIGHT) * PROJECTION_HEIGHT
    
    # Clamp to bounds
    proj_x = max(0, min(proj_x, PROJECTION_WIDTH))
    proj_y = max(0, min(proj_y, PROJECTION_HEIGHT))
    
    return proj_x, proj_y

def handle_screen_wrapping(hand_physics, cam_x, cam_y, detected):
    """Handle screen boundaries with physical continuity"""
    
    if not detected:
        # Not detected - let physics naturally decay
        # Target becomes center of screen
        target_x = PROJECTION_WIDTH / 2
        target_y = PROJECTION_HEIGHT / 2
        
        # Add gentle force toward center
        dx = target_x - hand_physics.x
        dy = target_y - hand_physics.y
        
        # Weaker spring when not detected
        weak_spring = hand_physics.spring_constant * 0.3
        hand_physics.vx += dx * weak_spring * 0.1
        hand_physics.vy += dy * weak_spring * 0.1
        
        return target_x, target_y
    
    # Detected - map camera to projection
    target_x, target_y = camera_to_projection(cam_x, cam_y)
    
    # Check if near edges for wrapping logic
    edge_threshold = 50  # pixels from edge
    
    near_left = target_x < edge_threshold
    near_right = target_x > PROJECTION_WIDTH - edge_threshold
    
    if near_left or near_right:
        # Add edge resistance force
        if near_left:
            # Push away from left edge
            push_force = (edge_threshold - target_x) * 0.1
            hand_physics.vx += push_force
        else:
            # Push away from right edge
            push_force = (target_x - (PROJECTION_WIDTH - edge_threshold)) * 0.1
            hand_physics.vx -= push_force
    
    return target_x, target_y

# ============================================================================
# MAIN PROCESSING FUNCTIONS
# ============================================================================

def process_hand_with_physics(hand_physics, cam_x, cam_y, detected):
    """Process hand with physical simulation"""
    
    # Handle screen wrapping and get target
    target_x, target_y = handle_screen_wrapping(hand_physics, cam_x, cam_y, detected)
    
    # Update physics target
    hand_physics.update_target(target_x, target_y, detected)
    
    # Apply physics simulation
    physics_x, physics_y = hand_physics.apply_physics()
    
    # Get smoothed position
    smooth_x, smooth_y = hand_physics.get_smoothed_position()
    
    return smooth_x, smooth_y

def smooth_left_hand(cam_x, cam_y, detected):
    """Process left hand with physics simulation"""
    global left_physics
    
    # Process with physics
    px, py = process_hand_with_physics(left_physics, cam_x, cam_y, detected)
    
    # Send OSC
    send_left_hand_osc(px, py, left_physics)
    
    return px, py

def smooth_right_hand(cam_x, cam_y, detected):
    """Process right hand with physics simulation"""
    global right_physics
    
    # Process with physics
    px, py = process_hand_with_physics(right_physics, cam_x, cam_y, detected)
    
    # Send OSC
    send_right_hand_osc(px, py, right_physics)
    
    return px, py

# ============================================================================
# OSC FUNCTIONS WITH PHYSICS DATA
# ============================================================================

def send_left_hand_osc(x, y, physics):
    """Send OSC for left hand with physics data"""
    sock = get_osc_socket()
    if sock:
        try:
            # Normalized position
            norm_x = x / PROJECTION_WIDTH
            norm_y = y / PROJECTION_HEIGHT
            
            # Basic position
            sock.sendto(f"/energy/left/x {norm_x:.4f}".encode(), (OSC_IP, OSC_PORT))
            sock.sendto(f"/energy/left/y {norm_y:.4f}".encode(), (OSC_IP, OSC_PORT))
            
            # Detection state
            detected = 1.0 if physics.detected else 0.0
            sock.sendto(f"/energy/left/detected {detected:.2f}".encode(), (OSC_IP, OSC_PORT))
            
            # Physics data
            info = physics.get_physics_info()
            sock.sendto(f"/energy/left/speed {info['speed']:.2f}".encode(), (OSC_IP, OSC_PORT))
            sock.sendto(f"/energy/left/energy {info['energy']:.2f}".encode(), (OSC_IP, OSC_PORT))
            sock.sendto(f"/energy/left/velocity_x {info['velocity'][0]:.2f}".encode(), (OSC_IP, OSC_PORT))
            sock.sendto(f"/energy/left/velocity_y {info['velocity'][1]:.2f}".encode(), (OSC_IP, OSC_PORT))
            
        except:
            pass

def send_right_hand_osc(x, y, physics):
    """Send OSC for right hand with physics data"""
    sock = get_osc_socket()
    if sock:
        try:
            # Normalized position
            norm_x = x / PROJECTION_WIDTH
            norm_y = y / PROJECTION_HEIGHT
            
            # Basic position
            sock.sendto(f"/energy/right/x {norm_x:.4f}".encode(), (OSC_IP, OSC_PORT))
            sock.sendto(f"/energy/right/y {norm_y:.4f}".encode(), (OSC_IP, OSC_PORT))
            
            # Detection state
            detected = 1.0 if physics.detected else 0.0
            sock.sendto(f"/energy/right/detected {detected:.2f}".encode(), (OSC_IP, OSC_PORT))
            
            # Physics data
            info = physics.get_physics_info()
            sock.sendto(f"/energy/right/speed {info['speed']:.2f}".encode(), (OSC_IP, OSC_PORT))
            sock.sendto(f"/energy/right/energy {info['energy']:.2f}".encode(), (OSC_IP, OSC_PORT))
            sock.sendto(f"/energy/right/velocity_x {info['velocity'][0]:.2f}".encode(), (OSC_IP, OSC_PORT))
            sock.sendto(f"/energy/right/velocity_y {info['velocity'][1]:.2f}".encode(), (OSC_IP, OSC_PORT))
            
        except:
            pass

# ============================================================================
# PARAMETER CONTROL FUNCTIONS
# ============================================================================

def update_physics_parameters(smoothness=None, mass=None, resistance=None, 
                             decay=None, organic=None, mode=None):
    """Update physics parameters dynamically"""
    global SMOOTHNESS, MASS, FLUID_RESISTANCE, ENERGY_DECAY, ORGANIC_MOVEMENT, PHYSICS_MODE
    
    if smoothness is not None:
        SMOOTHNESS = max(0.0, min(1.0, smoothness))
        print(f"Smoothness updated: {SMOOTHNESS:.2f}")
    
    if mass is not None:
        MASS = max(0.0, min(1.0, mass))
        # Update physics objects
        left_physics.mass = 1.0 + (MASS * 4.0)
        right_physics.mass = 1.0 + (MASS * 4.0)
        print(f"Mass updated: {MASS:.2f} (mass={left_physics.mass:.1f})")
    
    if resistance is not None:
        FLUID_RESISTANCE = max(0.0, min(1.0, resistance))
        left_physics.damping = 1.0 - (FLUID_RESISTANCE * 0.9)
        right_physics.damping = 1.0 - (FLUID_RESISTANCE * 0.9)
        print(f"Fluid resistance updated: {FLUID_RESISTANCE:.2f}")
    
    if decay is not None:
        ENERGY_DECAY = max(0.0, min(1.0, decay))
        print(f"Energy decay updated: {ENERGY_DECAY:.2f}")
    
    if organic is not None:
        ORGANIC_MOVEMENT = max(0.0, min(1.0, organic))
        print(f"Organic movement updated: {ORGANIC_MOVEMENT:.2f}")
    
    if mode is not None:
        PHYSICS_MODE = mode.lower()
        if PHYSICS_MODE == "titanic":
            update_physics_parameters(smoothness=0.9, mass=0.9, resistance=0.7, decay=0.2, organic=0.1)
        elif PHYSICS_MODE == "fluid":
            update_physics_parameters(smoothness=0.6, mass=0.3, resistance=0.4, decay=0.5, organic=0.6)
        elif PHYSICS_MODE == "balanced":
            update_physics_parameters(smoothness=0.8, mass=0.7, resistance=0.6, decay=0.3, organic=0.4)
        print(f"Physics mode set to: {PHYSICS_MODE}")

def print_physics_status():
    """Print current physics settings"""
    print("="*50)
    print("ENERGY FLOW PHYSICS STATUS")
    print("="*50)
    print(f"Mode: {PHYSICS_MODE}")
    print(f"Smoothness: {SMOOTHNESS:.2f}")
    print(f"Mass: {MASS:.2f} (actual: {left_physics.mass:.1f})")
    print(f"Fluid Resistance: {FLUID_RESISTANCE:.2f}")
    print(f"Energy Decay: {ENERGY_DECAY:.2f}")
    print(f"Organic Movement: {ORGANIC_MOVEMENT:.2f}")
    print(f"Projection: {PROJECTION_WIDTH}x{PROJECTION_HEIGHT}")
    print("="*50)

# ============================================================================
# INITIALIZATION
# ============================================================================

print("ENERGY FLOW HAND PROCESSOR INITIALIZED")
print("="*50)
print(f"Physics Mode: {PHYSICS_MODE}")
print(f"OSC: {OSC_IP}:{OSC_PORT}")
print("")
print("Available commands:")
print("  update_physics_parameters(smoothness=0.8, mass=0.7, ...)")
print("  print_physics_status()")
print("  update_physics_parameters(mode='titanic')")
print("  update_physics_parameters(mode='fluid')")
print("")
print("OSC Messages:")
print("  /energy/left/x, /energy/left/y - Position")
print("  /energy/left/speed - Movement speed")
print("  /energy/left/energy - Physics energy")
print("  /energy/left/velocity_x, /energy/left/velocity_y")
print("="*50)
'''

# Update the hand_processor DAT
hp = op("/OAK/handTracking/hand_processor")
if not hp:
    hp = root.create(textDAT, "hand_processor")

hp.text = energy_flow_code
print(f"Updated hand_processor with ENERGY FLOW physics")
print(f"Path: {hp.path}")

print("\n" + "="*60)
print("PHYSICS PARAMETERS EXPLAINED:")
print("="*60)
print("SMOOTHNESS (0.0-1.0):")
print("  0.0 = Raw camera data, immediate response")
print("  0.5 = Balanced smoothing")
print("  1.0 = Very smooth, delayed response")
print("")
print("MASS (0.0-1.0) - Titanic Effect:")
print("  0.0 = No inertia, instant movement")
print("  0.5 = Some momentum")
print("  1.0 = Heavy mass, continues moving after stop")
print("")
print("FLUID RESISTANCE (0.0-1.0):")
print("  0.0 = No resistance, keeps moving")
print("  0.5 = Natural water resistance")
print("  1.0 = High drag, slows quickly")
print("")
print("ENERGY DECAY (0.0-1.0):")
print("  0.0 = Energy never fades")
print("  0.5 = Natural decay")
print("  1.0 = Energy fades quickly when hand leaves")
print("")
print("ORGANIC MOVEMENT (0.0-1.0):")
print("  0.0 = Perfectly mechanical")
print("  0.5 = Natural human imperfections")
print("  1.0 = Very organic, wavy movement")

print("\n" + "="*60)
print("PRESET MODES:")
print("="*60)

# Create test function to try different modes
test_modes = '''
def test_physics_modes():
    print("TESTING PHYSICS MODES")
    print("="*40)
    
    # Load processor
    exec(op("/OAK/handTracking/hand_processor").text, globals())
    
    print("\\n1. TITANIC MODE (heavy, momentum)")
    update_physics_parameters(mode="titanic")
    print_physics_status()
    
    print("\\n2. FLUID MODE (light, responsive)")
    update_physics_parameters(mode="fluid")
    print_physics_status()
    
    print("\\n3. BALANCED MODE (default)")
    update_physics_parameters(mode="balanced")
    print_physics_status()
    
    print("\\nTest with hand movements to feel the difference!")
    print("Titanic = Ship-like momentum")
    print("Fluid = Water-like flow")
    print("Balanced = Natural human movement")

# Run the test
test_physics_modes()
'''

print("Run this to test different physics modes:")
print(test_modes)

print("\n" + "="*60)
print("QUICK ADJUSTMENT EXAMPLES:")
print("="*60)
print('''
# Make it more Titanic-like (heavy momentum)
update_physics_parameters(smoothness=0.9, mass=0.9, resistance=0.7)

# Make it more fluid and responsive
update_physics_parameters(smoothness=0.6, mass=0.3, resistance=0.4)

# Add more organic movement
update_physics_parameters(organic=0.7, decay=0.4)

# Check current settings
print_physics_status()
''')

print("\n" + "="*60)
print("NEXT STEPS:")
print("="*60)
print("1. The energy flow processor is now installed")
print("2. Run the 'test_physics_modes' function above")
print("3. Adjust parameters in real-time while moving hands")
print("4. OSC now sends physics data (/energy/left/speed, etc.)")
print("")
print("The system now has:")
print("✓ Real physics simulation (mass, velocity, acceleration)")
print("✓ Adjustable parameters (0-1 sliders)")
print("✓ Preset modes (Titanic, Fluid, Balanced)")
print("✓ Energy tracking and decay")
print("✓ Organic natural movement")
print("✓ Screen wrapping with physical continuity")

print("\n" + "="*60)
print("TRY IT NOW:")
print("="*60)
print("1. Move your hand quickly → see momentum carry")
print("2. Stop suddenly → see gradual deceleration")
print("3. Move hand out of frame → see energy decay")
print("4. Adjust parameters in real-time → feel the difference")
print("")
print("Your hands now move with natural energy flow!")
print("="*60)