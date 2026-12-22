"""
Exact real-world dimensional specifications for the Lamborghini Urus (in meters).
Coordinate system (Blender standard vehicle space):
  +X = Right (Passenger side LHD)
  +Y = Forward (Front bumper at +2.556)
  +Z = Up (Ground contact plane at Z = 0.000)
"""

# Overall real-world dimensions
LENGTH = 5.112
HALF_LEN = LENGTH / 2.0            # 2.556 m
WIDTH_BODY = 2.016
HALF_WIDTH = WIDTH_BODY / 2.0      # 1.008 m
HEIGHT = 1.638

# Wheelbase & Track (Corsa stance)
WHEELBASE = 3.003
Y_FRONT_AXLE = +WHEELBASE / 2.0    # +1.5015 m
Y_REAR_AXLE = -WHEELBASE / 2.0     # -1.5015 m

# 23-inch Taigete wheels & Pirelli P Zero tires
TIRE_RADIUS_F = 0.392              # 285/35 R23 (~784 mm OD)
TIRE_RADIUS_R = 0.392              # 325/30 R23 (~784 mm OD for uniform ground contact)
TIRE_WIDTH_F = 0.285
TIRE_WIDTH_R = 0.325
RIM_RADIUS = 0.292                 # 23" rim (~584 mm diameter)

# Wheel center X offsets (outer sidewall flush with flared haunches)
X_WHEEL_F = 0.855
X_WHEEL_R = 0.860

# Wheel arch opening dimensions (signature Lamborghini hexagonal arch)
ARCH_RADIUS_F = 0.448
ARCH_RADIUS_R = 0.454
ARCH_TOP_Z_F = 0.825
ARCH_TOP_Z_R = 0.835

# Chassis ride clearance
GROUND_CLEARANCE = 0.205

# Wheel position dictionary (FL, FR, RL, RR) in vehicle local coordinates
WHEEL_SPECS = {
    "FL": {"x": -X_WHEEL_F, "y": Y_FRONT_AXLE, "z": TIRE_RADIUS_F, "radius": TIRE_RADIUS_F, "width": TIRE_WIDTH_F, "is_front": True,  "side": -1},
    "FR": {"x": +X_WHEEL_F, "y": Y_FRONT_AXLE, "z": TIRE_RADIUS_F, "radius": TIRE_RADIUS_F, "width": TIRE_WIDTH_F, "is_front": True,  "side": +1},
    "RL": {"x": -X_WHEEL_R, "y": Y_REAR_AXLE,  "z": TIRE_RADIUS_R, "radius": TIRE_RADIUS_R, "width": TIRE_WIDTH_R, "is_front": False, "side": -1},
    "RR": {"x": +X_WHEEL_R, "y": Y_REAR_AXLE,  "z": TIRE_RADIUS_R, "radius": TIRE_RADIUS_R, "width": TIRE_WIDTH_R, "is_front": False, "side": +1},
}
