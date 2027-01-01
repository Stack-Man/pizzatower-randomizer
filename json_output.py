#Author: Stack Man
#Date: 11/30/2026

#Output generated levels to a JSON file

from level_objects import Level, TwowaySegment, BranchSegment
from json_objects import Door, Room, Path
import logging as log
import json
from settings import GrowthMode, TraversalMode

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
    def __init__(self, levels: list[Level], t_mode: TraversalMode, g_mode: GrowthMode, seed: int, version: str, max_levels: int, repeat_rooms: bool, target_rooms: int):

        self.levels : dict[str, LevelJSON] = {}
        self.t_mode = t_mode
        self.g_mode = g_mode
        self.seed = seed
        self.version = version
        self.max_levels = max_levels
        self.repeat_rooms = repeat_rooms
        self.target_rooms = target_rooms

        for L in levels:
            log.debug("Output %s", L.name)
            self.levels[L.name] = LevelJSON(L)

    def to_dict(self):
        return {
            "version": self.version,
            "seed": self.seed,
            "t_mode": self.t_mode.name,
            "g_mode": self.g_mode.name,
            "max_levels": self.max_levels,
            "repeat_rooms": self.repeat_rooms,
            "target_rooms": self.target_rooms,
            "levels": {
                name: level.to_dict()
                for name, level in self.levels.items()
            },
           
        }


class LevelJSON():
    def __init__(self, level: Level):

        self.name = level.name

        self.rooms : dict[str, RoomJSON] = {}

        i = 0

        for S in level.segments:

            i += 1

            log.debug("Output Segment %s",i)

            if (type(S) == TwowaySegment):

                self.add_rooms(S.rooms)
                self.add_rooms(S.loop_rooms, is_loop = True)

            elif (type(S) == BranchSegment):

                self.add_rooms(S.npt_rooms, is_NPT= True)
                self.add_rooms(S.pt_rooms, is_PT = True)

            pass
        
    def to_dict(self):
        return {
            "name": self.name,
            "rooms": {
                name: room.to_dict()
                for name, room in self.rooms.items()
            }
        }

    def add_or_update_room(self, R: Room, P: Path, is_PT = False, is_NPT = False, is_loop = False):
        #add R and set its target doors
        if R.name not in self.rooms:
        
            R_JSON = None

            if (is_PT):
                R_JSON = RoomJSON(R, P.exit_door, None)
            elif (is_NPT):
                R_JSON = RoomJSON(R, None, P.exit_door)
            else: #TW, exit is NPT target and start is PT target
                R_JSON = RoomJSON(R, P.start_door, P.exit_door)

            self.rooms[R.name]  = R_JSON

        #branch rooms repeat twice, once for PT once for NPT
        #take advantage of this to init the RoomJSON's other
        #target door for only the branch rooms
        #Loop rooms also repeat thrice
        elif R.name in self.rooms:

            R_JSON = self.rooms[R.name]

            if (is_PT):
                R_JSON.target_door_PT = P.exit_door

            #NPT rooms are processed first so the PT version should
            #be the second encounter FOR A BRANCH SEGMENT
            #however, a TW segment may have initialized the NPT version already
            #so just pass if that is the case (R exists and is_NPT)
            elif (is_NPT):
                R_JSON.target_door_NPT = P.exit_door
                pass

            elif (is_loop):

                #only the SECOND time loop room appears, set the 
                #target loop as the exit
                #the third time is the return trip
                if (not R_JSON.has_loop):
                    R_JSON.has_loop = True
                    R_JSON.target_door_loop = P.exit_door

                pass

            #if a branch is first then a TW, we can encounter this cass
            #so just pass
            else:
                pass #raise NotImplementedError(f"{R} encountered twice and not NPT, PT or LOOP")
                        

    def add_rooms(self, rooms, is_PT = False, is_NPT = False, is_loop = False):
        prev_R = None
        prev_P = None

        cur_R = None
        cur_P = None

        for R, P in rooms():
            R: Room
            P: Path

            log.debug("Output Room %s %s", R, P)

            #Add R to dict, updating target doors if
            #already present
            self.add_or_update_room(R, P, is_PT, is_NPT, is_loop)

            prev_R = cur_R
            cur_R = R

            prev_P = cur_P
            cur_P = P

            if (prev_R is not None and prev_P is not None):
                #Assign prev_P's exit to cur_P's start
                self.rooms[prev_R.name].add_door(prev_P.exit_door, cur_P.start_door, cur_R)

                #Assign cur_P's start to prev_P's exit
                self.rooms[cur_R.name].add_door(cur_P.start_door, prev_P.exit_door, prev_R)
            
            pass

        prev_R = None
        prev_P = None

        cur_R = None
        cur_P = None

def handle_name(name):
    match name:
        case "badland_5_2" | "badland_5_3":
            name = "badland_5"
        case "industrial_2_2":
            name = "industrial_2"
        case "forest_G5_2":
            name = "forest_G5"
        case "kidsparty_floor4_3_2":
            name = "kidsparty_floor4_3"
        case "ruin_11_2":
            name = "ruin_11"

    return name

class RoomJSON():
    def __init__(self, room: Room, target_PT: Door | None, target_NPT: Door | None):

        name = room.name

        #sections of badland_5, industrial_2, forest_G5, kidsparty_floor4_3, ruin_11
        #are treated as separate rooms during generation but need to be
        #renamed during output
        #badland_5 badland_5_2 and badland_5_3 
        #industrial_2 and industrial_2_2
        #forest_G5 and forest_G5_2
        #kidsparty_floor4_3 and kidsparty_floor4_3_2
        #ruin_11 and ruin_11_2

        #DONT override name here. keep unique name to avoid conflict when two rooms
        #are used in the same level.
        #logic is handled loader-side

        room.name = name

        self.name = room.name
        

        self.doors : dict[str, DoorJSON] = {}

        self.target_door_PT = target_PT
        self.target_door_NPT = target_NPT

        self.has_loop = False
        self.target_door_loop : Door | None = None

    def add_door(self, door: Door, target_door: Door, target_room: Room):
        self.doors[door.letter] = DoorJSON(door, target_door, target_room)

    def to_dict(self):
        result = {
            "name": self.name,
            "doors": {
                letter: door.to_dict()
                for letter, door in self.doors.items()
            },
            "target_door_PT": (
                self.target_door_PT.letter
                if self.target_door_PT is not None else None
            ),
            "target_door_NPT": (
                self.target_door_NPT.letter
                if self.target_door_NPT is not None else None
            ),
            "has_loop": self.has_loop,
        }

        if self.target_door_loop is not None:
            result["target_door_loop"] = self.target_door_loop.letter

        return result

class DoorJSON():
    def __init__(self, door: Door, target_door: Door, target_room: Room):
        self.letter = door.letter

        self.target_room = target_room.name

        self.target_letter = target_door.letter
        self.powerup = door.powerup

    def to_dict(self):
        result = {
            "letter": self.letter,
            "target_room": self.target_room,
            "target_letter": self.target_letter,
        }

        if (self.powerup is not None and
            self.powerup.powerup_type.name != "NONE"):
            result["powerup"] = self.powerup.to_json()

        return result
        

def output_levels(levels: list[Level], t_mode: TraversalMode, g_mode: GrowthMode, seed: int, version: str, max_levels: int, repeat_rooms: bool, target_rooms: int):

    output = OutputJSON(levels, t_mode, g_mode, seed, version, max_levels, repeat_rooms, target_rooms)

    # Write directly to a JSON file
    fn = str(seed) + "-" + str(t_mode.value) + "-" + str(g_mode.value) + "-" + version + ".json"

    with open(fn, "w") as file:
        json.dump(output.to_dict(), file, indent=4)

    log.info("Output %s levels as %s", len(levels), fn)

    

