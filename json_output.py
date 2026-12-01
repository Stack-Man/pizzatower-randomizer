#Author: Stack Man
#Date: 11/30/2026

#Output generated levels to a JSON file

from level_objects import Level, RoomPath, BranchRoomPath
from json_objects import Door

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

class OutputJSON():
    def __init__(self, levels: list[Level]):

        self.levels : dict[str, LevelJSON] = {}

        for L in levels:
            self.levels[L.name] = LevelJSON(L)

class LevelJSON():
    def __init__(self, level: Level):

        self.name = level.name

        self.rooms : dict[str, RoomJSON] = {}

        for S in level.segments:
            pass

class RoomJSON():
    def __init__(self, room_path: RoomPath | BranchRoomPath):

        self.name = room_path.room.name

        self.doors = dict[str, DoorJSON]

class DoorJSON():
    def __init__(self, door: Door):
        self.letter = door.letter
        self.target_room = ""
        self.target_letter = ""
        self.powerup = door.powerup
        

def output_levels(levels: list[Level]):
    raise NotImplementedError("Output Levels is not implemented!")

