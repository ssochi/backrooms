"""stretched_chair - the same dinette chair, but wrong: legs twice as long
(seat at 0.95 m), back stretched to match. Origin: floor, centred."""
from chair_dinette import build_chair


def build():
    return build_chair('stretched_chair', leg=2.15, back=1.9)
