"""kitchen_chair - a 1970s chrome dinette chair, olive vinyl. Seat 0.44 m.
Origin: floor, centred. Front faces -Y."""
from chair_dinette import build_chair


def build():
    return build_chair('kitchen_chair', leg=1.0, back=1.0)
