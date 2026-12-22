"""
Exact C2-continuous parametric proving-ground track path shared by both the
road/environment builder and the vehicle physics rig.
Provides exact world position (x, y, z=0), tangent T(s), right-normal R(s),
heading yaw psi(s), and signed curvature kappa(s) at any arc-length s in [-50, 360].
"""

import math
from mathutils import Vector

# Track layout arc-length milestones (meters)
S_MIN = -50.0
S_MAX = 360.0
ROAD_HALF_WIDTH = 5.6  # 11.2m wide 2-lane supercar proving ground


def curvature_at(s: float) -> float:
    """
    Signed curvature kappa(s) in rad/m (+ = left turn CCW, - = right turn CW).
    Smooth sin^2 clothoid-like transitions so steering rate & lateral jerk are zero at boundaries!
    """
    # Straight launch & high-speed acceleration zone: s <= 115
    # Sweeping RIGHT corner: s in [115, 156] (total angle ~ -66 deg, R_min ~ 17.8m -> ~10.5 deg visible steering!)
    if 115.0 < s < 156.0:
        u = (s - 115.0) / 41.0
        return -0.056 * (math.sin(math.pi * u) ** 2)
    # Counter-sweeping LEFT corner: s in [158, 196] (total angle ~ +57 deg, R_min ~ 19.2m)
    if 158.0 < s < 196.0:
        u = (s - 158.0) / 38.0
        return +0.052 * (math.sin(math.pi * u) ** 2)
    return 0.0


class TrackPath:
    """High-precision pre-integrated arc-length lookup table (0.1 m resolution + linear interp)."""

    def __init__(self, s_min=S_MIN, s_max=S_MAX, ds=0.1):
        self.s_min = s_min
        self.s_max = s_max
        self.ds = ds
        n = int(round((s_max - s_min) / ds)) + 1
        self.xs = [0.0] * n
        self.ys = [0.0] * n
        self.psis = [0.0] * n
        self.kappas = [0.0] * n

        # Integrate forward from s = 0 (origin (0, 0), heading psi = 0 along +Y)
        idx0 = int(round((0.0 - s_min) / ds))
        self.xs[idx0] = 0.0
        self.ys[idx0] = 0.0
        self.psis[idx0] = 0.0
        self.kappas[idx0] = curvature_at(0.0)

        # Forward integration from idx0 -> n-1 using midpoint RK2
        for i in range(idx0, n - 1):
            s_cur = s_min + i * ds
            s_mid = s_cur + 0.5 * ds
            k_mid = curvature_at(s_mid)
            psi_mid = self.psis[i] + 0.5 * ds * curvature_at(s_cur)
            # Heading psi=0 points along +Y: dx/ds = -sin(psi), dy/ds = +cos(psi)
            self.xs[i + 1] = self.xs[i] - math.sin(psi_mid) * ds
            self.ys[i + 1] = self.ys[i] + math.cos(psi_mid) * ds
            self.psis[i + 1] = self.psis[i] + k_mid * ds
            self.kappas[i + 1] = curvature_at(s_cur + ds)

        # Backward integration from idx0 -> 0 (straight line -Y)
        for i in range(idx0, 0, -1):
            s_cur = s_min + i * ds
            s_mid = s_cur - 0.5 * ds
            k_mid = curvature_at(s_mid)
            psi_mid = self.psis[i] - 0.5 * ds * curvature_at(s_cur)
            self.xs[i - 1] = self.xs[i] + math.sin(psi_mid) * ds
            self.ys[i - 1] = self.ys[i] - math.cos(psi_mid) * ds
            self.psis[i - 1] = self.psis[i] - k_mid * ds
            self.kappas[i - 1] = curvature_at(s_cur - ds)

    def sample(self, s: float):
        """Returns (pos_vec3, tangent_vec3, right_vec3, psi_rad, kappa)."""
        s_clamped = max(self.s_min, min(self.s_max - 1e-6, s))
        f = (s_clamped - self.s_min) / self.ds
        i = int(f)
        t = f - i
        i1 = min(i + 1, len(self.xs) - 1)
        x = self.xs[i] + (self.xs[i1] - self.xs[i]) * t
        y = self.ys[i] + (self.ys[i1] - self.ys[i]) * t
        psi = self.psis[i] + (self.psis[i1] - self.psis[i]) * t
        kap = self.kappas[i] + (self.kappas[i1] - self.kappas[i]) * t
        # Forward tangent T = (-sin(psi), cos(psi), 0), Right vector R = (cos(psi), sin(psi), 0)
        T = Vector((-math.sin(psi), math.cos(psi), 0.0))
        R = Vector((math.cos(psi), math.sin(psi), 0.0))
        return Vector((x, y, 0.0)), T, R, psi, kap


# Singleton instance for fast reuse across modules
TRACK = TrackPath()
