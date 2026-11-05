# t_radar.py - "SIGNAL OPERATOR" radar/drone station (Outbreak Zero TD)
# Shelter container with a rotating phased-array radar on a telescopic mast, a drone landing pad with
# a parked quadcopter, comms antennas, generator, cable runs and a camo net.
from math import degrees
from wlib import *
from t_common import *

THEME = "cool"


def quad(M, ox, oy, oz):
    box("DroneBody", (0.3, 0.2, 0.08), (ox, oy, oz + 0.06), mat=M['dark'], bevel=0.02)
    for i in range(4):
        a = radians(45 + i * 90)
        x, y = ox + cos(a) * 0.22, oy + sin(a) * 0.22
        beam("DroneArm%d" % i, (ox, oy, oz + 0.07), (x, y, oz + 0.07), 0.025, 0.02, M['dark'], bevel=0.003)
        cyl("DroneMotor%d" % i, 0.025, 0.04, (x, y, oz + 0.07), axis='Z', segs=16, mat=M['gunmetal'], bevel=0.002)
        cyl("DroneProp%d" % i, 0.1, 0.004, (x, y, oz + 0.115), axis='Z', segs=24, mat=M['polymer'], bevel=0)
    cyl("DroneCam", 0.03, 0.04, (ox + 0.14, oy, oz + 0.02), axis='X', segs=16, mat=M['lens'], bevel=0)
    box("DroneLED", (0.01, 0.06, 0.01), (ox - 0.15, oy, oz + 0.08), mat=M['red'], bevel=0)


def build(M):
    tmats(M)
    begin_weapon("radar")
    pad(M, r=1.5)
    group("shelter")
    box("Shelter", (1.3, 0.8, 0.75), (0.3, 0.35, 0.375), mat=M['od'], bevel=0.02)
    for k in range(9):
        box("Corrugation%d" % k, (0.012, 0.82, 0.7), (-0.32 + k * 0.155, 0.35, 0.37), mat=M['od'], bevel=0.003)
    box("ShelterDoor", (0.02, 0.4, 0.6), (0.96, 0.35, 0.33), mat=M['od'], bevel=0.006)
    cyl("DoorHandle", 0.012, 0.05, (0.975, 0.48, 0.35), axis='X', segs=12, mat=M['steel'], bevel=0)
    box("AC", (0.25, 0.04, 0.2), (0.6, -0.07, 0.55), mat=M['steel'], bevel=0.008)
    for k in range(5):
        box("ACFin%d" % k, (0.22, 0.01, 0.005), (0.6, -0.092, 0.48 + k * 0.035), mat=M['dark'], bevel=0)
    text("ShelterTxt", "SIGNAL // OZ-3 RADAR", 0.045, (0.25, -0.052, 0.4), rot=(90, 0, 0), mat=M['engrave'])
    # camo net draped over a frame
    for x in (-0.4, 1.0):
        for y in (-0.1, 0.8):
            pipe("NetPole%d%d" % (int(x * 10), int(y * 10)), [(x, y, 0.0), (x, y, 0.95)], 0.012, smooth=False, mat=M['dark'])
    box("CamoNet", (1.5, 1.0, 0.02), (0.3, 0.35, 0.96), rot=(2, -3, 0), mat=M['bag'], bevel=0.0)
    # mast + rotating array
    group("mast")
    for k, (r, h) in enumerate(((0.07, 0.6), (0.055, 0.55), (0.04, 0.5))):
        cyl("Mast%d" % k, r, h, (-0.55, -0.45, k * 0.55), axis='Z', segs=24, mat=M['steel'], bevel=0.002)
    tube("MastCollar", 0.08, 0.04, 0.04, (-0.55, -0.45, 0.58), axis='Z', segs=24, mat=M['dark'], bevel=0.002)
    cyl("Turntable", 0.12, 0.08, (-0.55, -0.45, 1.6), axis='Z', segs=32, mat=M['gunmetal'], bevel=0.004)
    prev = sub("Array", (-0.55, -0.45, 1.78), (0, 0, 25))
    box("ArrayPanel", (0.06, 0.9, 0.5), (0, 0, 0.1), rot=(0, -12, 0), mat=M['white'], bevel=0.015)
    for i in range(8):
        for j in range(4):
            box("Elem%d%d" % (i, j), (0.004, 0.08, 0.08), (0.033, -0.38 + i * 0.108, -0.08 + j * 0.11), rot=(0, -12, 0), mat=M['dark'], bevel=0)
    box("ArrayLED", (0.01, 0.6, 0.01), (0.04, 0, 0.36), rot=(0, -12, 0), mat=M['cyan'], bevel=0)
    end_sub(prev)
    # whip antennas
    for k, (x, y, h) in enumerate(((0.85, 0.7, 1.6), (0.8, 0.05, 1.3))):
        pipe("Whip%d" % k, [(x, y, 0.75), (x, y, h)], 0.006, smooth=False, mat=M['dark'])
        cyl("WhipTip%d" % k, 0.01, 0.015, (x, y, h), axis='Z', segs=12, mat=M['red'], bevel=0)
    # drone pad
    group("drone")
    cyl("DronePad", 0.4, 0.03, (-0.6, 0.55, 0.0), axis='Z', segs=48, mat=M['dark'], bevel=0.004)
    text("PadH", "H", 0.3, (-0.6, 0.55, 0.031), rot=(0, 0, 0), mat=M['hazard'])
    quad(M, -0.6, 0.55, 0.03)
    # generator + cables
    group("power")
    box("Gen", (0.4, 0.3, 0.28), (1.0, -0.6, 0.14), mat=M['tan'], bevel=0.012)
    pipe("GenCable", [(0.85, -0.55, 0.05), (0.7, -0.3, 0.01), (0.5, -0.05, 0.1)], 0.014, mat=M['cable'])
    pipe("MastCable", [(-0.2, -0.05, 0.3), (-0.4, -0.3, 0.05), (-0.53, -0.42, 0.3)], 0.012, mat=M['cable'])
