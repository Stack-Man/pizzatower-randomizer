from json_objects import *
from enums import *
from json_keys import *
from settings import *
from colors import WARNING, CAUTION, RESET
import logging as log

from json_modify_room import modify_room
from json_double_booking import mark_if_double_bookable

#-------------------
#   JSON to Object
#-------------------


def json_to_rooms(json):
    json_rooms = json[JSON_ROOMS]
    rooms = []

    for json_room in json_rooms:
        room = json_to_room(json_room)

        if (room.name == "freezer_9"):
            log.warning("%sfreezer_9 is being skipped! needs self loop handling in select_rooms.py%s", WARNING, RESET)
            continue
        elif (room.name == "forest_G1"):
            log.warning("%sforest_G1 is being skipped! needs self loop handling in select_rooms.py%s", WARNING, RESET)
            continue
        #elif (room.name == "industrial_2" or room.name == "industrial_2_2"):
            #log.warning("%sindustrial_2 is being skipped! needs obj_cullsystem logic in rando loader code%s", WARNING, RESET)
            #continue
        elif (room.name == "minigolf_8"):
            minigolf_8 = modify_room(room, "minigolf_8")
            rooms.append(minigolf_8)
            continue
        elif (room.name == "kidsparty_floor4_3_2" or room.name == "badland_5_2" or room.name == "badland_5_3" or room.name == "industrial_2_2"
               or room.name == "forest_G5_2" or room.name == "ruin_11_2"):
            log.warning("%s%s is being skipped! needs unique room name handling%s", WARNING, room.name, RESET)
            continue
        elif(room.name == "war_1"):
            room.room_type = RoomType.WAR_START
            rooms.append(room)
            log.debug("ADDED WAR_1 as WAR_START")
            continue
        elif(room.name == "war_13"):
            room.room_type = RoomType.WAR_EXIT
            rooms.append(room)
            log.debug("ADDED WAR_13 as WAR_EXIT")
            continue
        elif(room.name == "tower_entrancehall"):
            room.room_type = RoomType.CTOP_EXIT
            rooms.append(room)
            log.debug("ADDED tower_entrancehall as CTOP_EXIT")
            continue
        elif(room.name == "tower_finalhallway"):
            room.room_type = RoomType.CTOP_START
            rooms.append(room)
            log.debug("ADDED tower_finalhallway as CTOP_START")
            continue

        #skip rooms with one or less transitions if disallowed
        if (not JSON_ROOMS_ALLOW_LOOP_ROOMS and room.room_type == RoomType.LOOP):
            continue

        if (not JSON_ROOMS_ALLOW_NO_TRANSITION_ROOMS and len(room.doors) <= 0):
            continue

        if (not JSON_ROOMS_ALLOW_BRANCH_ROOMS and (room.room_type == RoomType.BRANCH or room.branch_type is not BranchType.NONE)):
            continue

        #disallow branches that are not extra
        #this keeps entrance and john branches
        if (JSON_DISALLOW_NON_EXTRA_BRANCHES 
            and room.room_type == RoomType.BRANCH
            and not room.branch_type in [BranchType.EXTRA_ANY, BranchType.EXTRA_END, BranchType.EXTRA_START]):
           
            continue

        if (room.room_type == RoomType.NORMAL):
            mark_if_double_bookable(room)
            
        rooms.append(room)

    
        
    return rooms


def json_to_room(json_room):

    is_john_room = JSON_JOHN in json_room
    is_entrance_room = JSON_ENTRANCE in json_room
    room_name = json_room[JSON_ROOM_NAME]
    is_forced_branch_any = JSON_FORCED_BRANCH_ANY in json_room
    is_forced_branch_start = JSON_FORCED_BRANCH_START in json_room
    is_forced_branch_end = JSON_FORCED_BRANCH_END in json_room
    is_extra_branch = JSON_EXTRA_BRANCH in json_room
    needs_self_loop = JSON_NEEDS_SELF_LOOP in json_room

    #log.debug("Parsing %s", room_name)
    
    doors = json_to_doors(json_room)
    
    paths = doors_to_paths(doors, is_john_room)
    
    room = Room(room_name, doors, paths, is_john_room, is_entrance_room, 
                is_forced_branch_any, is_forced_branch_start, is_forced_branch_end, is_extra_branch, 
                needs_self_loop)
    
    room.branch_type = get_branch_type(room)
    
    room.room_type =  get_room_type(room)

    return room

def json_to_doors(json_room):
    if JSON_DOORS not in json_room:
        return []
    
    doors = []
    json_doors = json_room[JSON_DOORS]
    
    for json_door in json_doors:
        door = json_to_door(json_door)

        #skip loop doors if loop doors is disallowed
        if (not JSON_DOORS_ALLOW_LOOP_DOORS and door.is_loop):
            continue

        if (not JSON_DOORS_ALLOW_TAXI_OR_ROCKET_DOORS and (door.door_type == DoorType.ROCKET or door.door_type == DoorType.TAXI)):
                    continue

        doors.append(door)

    return doors

def json_to_door(json_door):

   
    
    letter = json_door.get(DOOR_LETTER)
    j_door_type = json_door.get(DOOR_TYPE)
    j_door_dir = json_door.get(DOOR_DIR)

    #log.debug("Parsing %s", letter)

    door_dir = get_dir(j_door_dir)
    door_type = get_door_type(j_door_type)

    is_branch = DOOR_BRANCH in json_door or (JSON_USE_EXTRA_BRANCHES and DOOR_EXTRA_BRANCH in json_door)
    is_branch_start = DOOR_BRANCH_START in json_door
    is_branch_end = DOOR_BRANCH_END in json_door
    initially_blocked = DOOR_INITIALLY_BLOCKED in json_door
    
    path_time = get_path_time(json_door)
    
    access_type = AccessType.ANY

    if DOOR_START_ONLY in json_door:
        access_type = AccessType.STARTONLY
    elif DOOR_EXIT_ONLY in json_door:
        access_type = AccessType.EXITONLY
    
    #if used as a start, must be this time
    path_time_if_start = path_time

    if DOOR_PIZZATIMESTART in json_door:
        path_time_if_start = PathTime.PIZZATIME
    elif DOOR_NOTPIZZATIMESTART in json_door:
        path_time_if_start = PathTime.NOTPIZZATIME

    path_time_if_exit = path_time

    if DOOR_PIZZATIMEEXIT in json_door:
        path_time_if_exit = PathTime.PIZZATIME

    #if notpizzatime, must be used as an exit
    if_notpizzatime_exit_only = DOOR_NOTPIZZATIMEEXITONLY in json_door

    is_loop = DOOR_LOOP in json_door

    exception_type = ExceptionType.NONE

    if (DOOR_BADLANDS_5A_EXCEPTION in json_door):
        exception_type = ExceptionType.BADLANDS_5A_B
    elif (DOOR_TRICKYTREAT_6_EXCEPTION in json_door):
        exception_type = ExceptionType.TRICKYTREAT_6_A
    elif (DOOR_CHATEAU_5_EXCEPTION in json_door):
        exception_type = ExceptionType.CHATEAU_5_C

    powerup = json_to_powerup(json_door)

    door = Door(letter,
                door_type,
                door_dir,
                is_branch,
                is_branch_start,
                is_branch_end,
                initially_blocked,
                path_time,
                access_type,
                path_time_if_start,
                if_notpizzatime_exit_only,
                is_loop,
                powerup = powerup,
                path_time_if_exit = path_time_if_exit,
                exception_type = exception_type
                )
    
    return door

def json_to_powerup(json_door):

    powerup_block = json_door.get(JSON_POWERUP, None)

    if not powerup_block:
        return Powerup(PowerupType.NONE, PathTime.BOTH)
    else:

        powerup_name = powerup_block.get(JSON_POWERUP_TYPE, "")
        powerup_type = PowerupType.NONE

        if (powerup_name == JSON_SATAN):
            powerup_type = PowerupType.SATAN
        elif (powerup_name == JSON_GUSTAVO):
            powerup_type = PowerupType.GUSTAVO
        elif (powerup_name == JSON_SHOTGUN):
            powerup_type = PowerupType.SHOTGUN
        elif (powerup_name == JSON_ROCKET):
            powerup_type = PowerupType.ROCKET
        elif (powerup_name == JSON_GHOSTKING):
            powerup_type = PowerupType.GHOSTKING
        elif (powerup_name == JSON_GHOSTKING_BALL):
            powerup_type = PowerupType.GHOSTKING_BALL
        elif (powerup_name == JSON_BARREL):
            powerup_type = PowerupType.BARREL
        else:
            raise NotImplementedError(f"Powerup not implemented for type {powerup_type} from {powerup_name}")

        powerup_time = PathTime.BOTH

        if (DOOR_PIZZATIME in powerup_block):
            powerup_time = PathTime.PIZZATIME
        elif (DOOR_NOTPIZZATIME in powerup_block):
            powerup_time = PathTime.NOTPIZZATIME

        return Powerup(powerup_type, powerup_time)

#--------------------
#   Object to Object
#--------------------

def doors_to_paths(doors, is_john_room):
    paths = []
    
    #for every door
    for a in range(0, len(doors)):

        door_a = doors[a]

        #handle one door rooms
        c = a if len(doors) <= 1 else a + 1
        
        #for every door after that
        for b in range(c, len(doors)):

            door_b = doors[b]

            path_ab = doors_to_path(door_a, door_b, is_john_room)
            path_ba = doors_to_path(door_b, door_a, is_john_room)

            if path_ab != None:
                paths.append(path_ab)
            
            #don't double add loop paths
            if path_ba != None and door_a.letter != door_b.letter:
                paths.append(path_ba)
    
    return paths

def doors_to_path(start_door, exit_door, is_john_room):

    #add exception for chateau_5's branch door, must be exit only for NPT but start for PT
    chateau_5_exception = start_door.exception_type == ExceptionType.CHATEAU_5_C and exit_door.exit_path_time is not PathTime.NOTPIZZATIME

    #badland_5a B exit is start only but gets used as a PT path for branches
    badland_5a_exception = exit_door.exception_type == ExceptionType.BADLANDS_5A_B

    #trickytreat_6 A can be used as start for PT branch after used as exit for NPT branch
    trickytreat_6_exception = start_door.exception_type == ExceptionType.TRICKYTREAT_6_A

    if (badland_5a_exception):
        badland_5a_path = Path(start_door, exit_door, False, False)
        badland_5a_path.exception_type = ExceptionType.BADLANDS_5A_B
        return badland_5a_path
    elif(trickytreat_6_exception):
        trickytreat_6_path = Path(start_door, exit_door, False, False)
        trickytreat_6_path.exception_type = ExceptionType.TRICKYTREAT_6_A
        return trickytreat_6_path

    #start is exitonly or exit is startonly
    #except chateau_5 which allows exitonly for NPT and startonly for PT
    if not chateau_5_exception and (start_door.access_type == AccessType.EXITONLY or exit_door.access_type == AccessType.STARTONLY):
        return None

    #path time mismatch, unless it is in a john room
    #path times of start and exit must match or at least one is BOTH
    
    one_is_both = start_door.start_path_time is PathTime.BOTH or exit_door.exit_path_time is PathTime.BOTH
    times_match = start_door.start_path_time is exit_door.exit_path_time
    
    if not is_john_room and not times_match and not one_is_both:
        return None
    
    #oneway = start or exit only but not initially blocked
    #initially_blocked is processed from the door itself in the objects to graph stage TODO: is it still after refactor?
    is_oneway = (start_door.access_type == AccessType.STARTONLY and not start_door.initially_blocked) or (exit_door.access_type == AccessType.EXITONLY and not exit_door.initially_blocked)

    is_loop = start_door.is_loop or exit_door.is_loop

    path = Path(start_door, exit_door, is_oneway, is_loop)

    
    #log(f"  Created {path}")
    
    #if(LOGGING):
        #path.print_stats_extended()

    return path

#-------------------
#   Object Helpers
#-------------------
def get_branch_type(room):
    if (room.is_extra_branch and JSON_USE_EXTRA_BRANCHES):

        if (room.is_forced_branch_end):
            return BranchType.EXTRA_END
        elif (room.is_forced_branch_start):
            return BranchType.EXTRA_START
        else:
            return BranchType.EXTRA_ANY
        
    elif (room.is_extra_branch and not JSON_USE_EXTRA_BRANCHES):
        return BranchType.NONE
    
    #branchstart and branchend values mean the door is a branchmid?
    if room.has_john and has_NPT_to_PT_path(room):
        return BranchType.END
    
    if room.has_entrance and has_entrance_branch_paths(room):
        return BranchType.START

    if room.is_forced_branch_any:
        return BranchType.FORCED_ANY

    if room.is_forced_branch_start:
        return BranchType.FORCED_START

    if room.is_forced_branch_end:
        return BranchType.FORCED_END

    has_branch_NPT = False
    has_NPT_branch = False
    has_branch_PT = False
    has_PT_branch = False
    
    for path in room.paths:
        is_branch_NPT = branch_NPT(path)
        is_NPT_branch = NPT_branch(path)
        is_branch_PT = branch_PT(path)
        is_PT_branch = PT_branch(path)
        
        has_branch_NPT = has_branch_NPT or is_branch_NPT
        has_NPT_branch = has_NPT_branch or is_NPT_branch
        has_branch_PT = has_branch_PT or is_branch_PT
        has_PT_branch = has_PT_branch or is_PT_branch
    
    for door in room.doors:
        if (door.branchstart or door.branchend):
            return BranchType.MID
    
    if (has_branch_NPT and not has_NPT_branch) or (has_PT_branch and not has_branch_PT):
        return BranchType.START
    
    if (has_NPT_branch and not has_branch_NPT) or (has_branch_PT and not has_PT_branch):
        return BranchType.END
    
    if (has_branch_NPT and has_NPT_branch) or (has_branch_PT and has_PT_branch):
        return BranchType.ANY
    
    return BranchType.NONE

#branch_NPT = path starts at branch and is NPT
#NPT_branch = path ends at branch and is (NPT or [oneway and not PT])
#branch_PT = path start at branch is PT
#PT_branch = path end at branch is (PT or [oneway and not NPT])

#paths start at branch must be the correct time (IE not only oneway)
#otherwise nothing stops the player from doubling back the wrong way
def has_entrance_branch_paths(room):
    has_entrance_NPT = False
    has_PT_entrance = False
    
    for path in room.paths:
        if path.start_door.door_type == DoorType.LEVELDOOR and path.exit_door.exit_path_time == PathTime.NOTPIZZATIME:
            has_entrance_NPT = True
        elif path.start_door.start_path_time == PathTime.PIZZATIME and path.exit_door.door_type == DoorType.LEVELDOOR:
            has_PT_entrance = True
    
    return has_entrance_NPT and has_PT_entrance

def has_NPT_to_PT_path(room):
    for path in room.paths:
        if path.start_door.start_path_time == PathTime.NOTPIZZATIME and path.exit_door.exit_path_time == PathTime.PIZZATIME:
            return True
    
    return False

def branch_NPT(path):
    return branch_TIME(path, PathTime.NOTPIZZATIME)

def NPT_branch(path):
    return TIME_branch(path, PathTime.NOTPIZZATIME, PathTime.PIZZATIME)

def branch_PT(path):
    return branch_TIME(path, PathTime.PIZZATIME)

def PT_branch(path):
    return TIME_branch(path, PathTime.PIZZATIME, PathTime.NOTPIZZATIME)

def branch_TIME(path, time):
    #return path.start_door.branch and path.path_time == time
    return path.start_door.branch and path.exit_door.exit_path_time == time
    #return path.start_door.branch and path.exit_door.exit_path_time in [time, PathTime.BOTH]

def TIME_branch(path, time, wrong_time):
    return path.exit_door.branch and (path.start_door.start_path_time == time or path.oneway) and path.start_door.start_path_time is not wrong_time
    #return path.exit_door.branch and (path.start_door.start_path_time in [time, PathTime.BOTH] or path.oneway) and path.start_door.start_path_time is not wrong_time

def get_room_type(room):
    if (room.has_john):
        return RoomType.JOHN
    
    if (room.has_entrance):
        return RoomType.ENTRANCE

    #Any of Extras are used as normal rooms
    if (not room.branch_type in [BranchType.NONE, BranchType.EXTRA_START, BranchType.EXTRA_END, BranchType.EXTRA_ANY]):
        return RoomType.BRANCH
    
    #has 1 path AND that path is to the same door
    if (len(room.paths) == 1):
        
        path = room.paths[0]
        
        if (path.start_door.letter == path.exit_door.letter):
            return RoomType.LOOP
    
    return RoomType.NORMAL

def get_dir(j_door_dir):
    if j_door_dir is None:
        return DoorDir.NONE
    elif j_door_dir == "up":
        return DoorDir.UP
    elif j_door_dir == "down":
        return DoorDir.DOWN
    elif j_door_dir == "left":
        return DoorDir.LEFT
    elif j_door_dir == "right":
        return DoorDir.RIGHT
    else:
        return DoorDir.ANY

def flip_dir(door_dir):
    if door_dir == DoorDir.UP:
        return DoorDir.DOWN
    elif door_dir == DoorDir.DOWN:
        return DoorDir.UP
    elif door_dir == DoorDir.LEFT:
        return DoorDir.RIGHT
    elif door_dir == DoorDir.RIGHT:
        return DoorDir.LEFT
    else:
        return door_dir

def get_path_time(j_door):
    if (DOOR_PIZZATIME in j_door):
        return PathTime.PIZZATIME
    elif (DOOR_NOTPIZZATIME in j_door):
        return PathTime.NOTPIZZATIME
    else:
        return PathTime.BOTH

def get_door_type(j_door_type):
    if j_door_type is None:
        return DoorType.NONE
    elif j_door_type == "horizontal":
        return DoorType.HORIZONTAL
    elif j_door_type == "vertical":
        return DoorType.VERTICAL
    elif j_door_type == "door":
        return DoorType.DOOR
    elif j_door_type == "box":
        return DoorType.BOX
    elif j_door_type == "secret":
        return DoorType.SECRET
    elif j_door_type == "rocket":
        return DoorType.ROCKET
    elif j_door_type == "taxi":
        return DoorType.TAXI
    elif j_door_type == "leveldoor":
        return DoorType.LEVELDOOR
    else:
        return DoorType.ANY