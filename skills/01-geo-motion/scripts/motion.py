"""Frame-accurate beat markers and local-space camera utilities. Python 3.9+."""
import argparse
import math
from fractions import Fraction


def frame_at(seconds, fps):
    """Zero-based nearest frame. Ties go toward the later frame."""
    fps = Fraction(str(fps))
    if fps <= 0:
        raise ValueError("fps must be positive")
    return math.floor(Fraction(str(seconds)) * fps + Fraction(1, 2))


def beat_time(beat, bpm, first=0):
    bpm = Fraction(str(bpm))
    if bpm <= 0:
        raise ValueError("bpm must be positive")
    return Fraction(str(first)) + Fraction(str(beat)) * 60 / bpm


def _vec(p):
    v = tuple(float(t) for t in p)
    if len(v) != 3 or not all(map(math.isfinite, v)):
        raise ValueError("expected three finite coordinates")
    return v


def _sub(a, b):
    return tuple(x-y for x, y in zip(a, b))


def _dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def _unit(v):
    n = math.hypot(*v)
    if n < 1e-12:
        raise ValueError("degenerate camera basis")
    return tuple(i/n for i in v)


def _cross(a, b):
    x, y, z = a
    i, j, k = b
    return y*k-z*j, z*i-x*k, x*j-y*i


def project(eye, target, width, height, fov=48, up=(0, 0, 1), near=0.01):
    """Return point -> (x_px, y_px, depth) or None behind the near plane.

    fov is vertical, in degrees. Image origin is top left. For nadir views
    pass up=(0, 1, 0). Off-screen points remain available for line clipping.
    """
    if not (0 < fov < 180 and width > 0 and height > 0 and near > 0):
        raise ValueError("invalid field of view, resolution or clipping plane")
    origin = _vec(eye)
    forward = _unit(_sub(_vec(target), origin))
    right = _unit(_cross(forward, _vec(up)))
    top = _cross(right, forward)
    focal = height * .5 / math.tan(math.radians(fov) * .5)

    def pixel(point):
        v = _sub(_vec(point), origin)
        z = _dot(v, forward)
        if z < near:
            return None
        return (width*.5 + _dot(v, right)*focal/z,
                height*.5 - _dot(v, top)*focal/z, z)
    return pixel


def first_hit(start, end, obstacles):
    """Closest closed box hit on a finite segment, including grazing contacts.

    obstacles yields (id, min_xyz, max_xyz). Exclude the target's own geometry.
    Returns (id, hit_xyz, distance) or None. Use consistent local length units.
    """
    a, b = _vec(start), _vec(end)
    v = _sub(b, a)
    length = math.hypot(*v)
    if length == 0:
        raise ValueError("zero-length sightline")
    best = None
    for key, low, high in obstacles:
        lo, hi = _vec(low), _vec(high)
        if any(l > h for l, h in zip(lo, hi)):
            raise ValueError("reversed box bounds")
        enter, leave = 0., 1.
        for o, d, l, h in zip(a, v, lo, hi):
            if d == 0:
                if not l <= o <= h:
                    break
            else:
                p, q = (l-o)/d, (h-o)/d
                enter, leave = max(enter, min(p, q)), min(leave, max(p, q))
                if enter > leave:
                    break
        else:
            distance = enter*length
            if best is None or distance < best[2]:
                best = key, tuple(o+enter*d for o, d in zip(a, v)), distance
    return best


def main():
    p = argparse.ArgumentParser(description="Convert music cues to frame numbers.")
    p.add_argument("--fps", required=True, help="integer, decimal or fraction")
    p.add_argument("--bpm")
    p.add_argument("--first", help="time of beat 0 on the edited timeline")
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--beats", nargs="+")
    g.add_argument("--seconds", nargs="+")
    args = p.parse_args()
    if args.beats and not args.bpm:
        p.error("--beats requires --bpm")
    if args.seconds and (args.bpm or args.first):
        p.error("--seconds uses measured times without --bpm or --first")
    try:
        if args.beats:
            cues = [beat_time(i, args.bpm, args.first or 0) for i in args.beats]
        else:
            cues = [Fraction(i) for i in args.seconds]
        result = [(s, frame_at(s, args.fps)) for s in cues]
    except (ValueError, ZeroDivisionError) as exc:
        p.error(str(exc))
    print("seconds,frame")
    for s, frame in result:
        print(f"{float(s):.6f},{frame}")


if __name__ == "__main__":
    main()
