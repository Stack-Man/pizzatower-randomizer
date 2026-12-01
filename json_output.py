#Author: Stack Man
#Date: 11/30/2026

#Output generated levels to a JSON file

from level_objects import Level

#JSON:
#seed, settings, levels

#LEVEL:
#name, rooms

#ROOM:
#name, doors, target door PT, target door NPT

#DOOR:
#letter, target room, target letter, powerup

#POWERUP:
#name, time

def output_levels(levels: list[Level]):
    raise NotImplementedError("Output Levels is not implemented!")

