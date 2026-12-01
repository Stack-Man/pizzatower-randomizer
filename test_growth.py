#Author: Stack Man
#Date: 11/18/2026

from level_generate import generate_base_levels
from level_segment_generator import ej_or_ejb_segment_forced
from level_grow import grow_levels, grow_levels_track_size
from settings import GrowthMode, TraversalMode
from level_objects import Level 
from graph_create import FlowGraphHandler
from graph_objects import PathEdge, PathList, DoorNode

from perf_counter import print_perf
from json_parse import FILENAMES

from level_generate import get_SD_FG

import log_config
import logging as log
from perf_counter import get_perf, PerfType
from profiler import profile_test

grow = GrowthMode.EQUAL_LENGTH
traverse = TraversalMode.DIRECTIONAL_OR_DOORS
fn = FILENAMES
seed = 9

from level_get_traversal import failed_pair, failed_pair_rooms, failed_pair_rooms_count

def test_growth():
    levels, FG = generate_base_levels(fn = fn, traversal_mode=traverse, seed=seed)

    log.debug("Generated %i levels in %s\n\n\n", len(levels), get_perf(PerfType.GEN))

    #print_levels(levels)

    test_no_duplicate_rooms(levels)

    #grown_levels = grow_levels_track_size(levels, FG, grow)

    #test_no_duplicate_rooms(grown_levels)

    #print_levels(grown_levels)

    return len(levels)

    #print_failed_pairs(failed_pair)

def print_failed_pairs(failed_pair: dict[tuple[DoorNode, DoorNode], int]):

    log.debug("Times traversal failed for each pair: ")

    for SD, count in sorted(failed_pair.items(), key= lambda x: x[1], reverse=True):

        rooms = ", ".join(
            f"\n({a}, {b}): {failed_pair_rooms_count.get((a, b), 0)}"
            for a, b in failed_pair_rooms[SD]
        )

        log.debug("%s to %s: %s --- %s", SD[0], SD[1], count, rooms)

def test_no_duplicate_rooms(grown_levels: list[Level]):

    #room name and the level that used it
    used_rooms : dict[str, str] = {}
    levels_by_name : dict[str, Level] = {}

    for level in grown_levels:

        level_name = level.segments[0].start_room.room.name
        levels_by_name[level_name] = level

        for seg in level.segments:

            #dont iterate over SD rooms since those are duplicated
            #between adjacent segments
            for room in seg.btw_rooms():

                if room.room.name in used_rooms:

                
                    log.debug(level)
                    log.debug(levels_by_name[used_rooms[room.room.name]])

                    raise NotImplementedError(f"Duplicate room {room.room.name} between {level_name} and {used_rooms[room.room.name]}")
                else:
                    used_rooms[room.room.name] = level_name
        
def test_growth_forced(A: str, B: str):
    SD, FG = get_SD_FG(fn = fn, traversal_mode=traverse)

    level = level_generate_forced(FG, SD, A, B)

    grown_levels = grow_levels_track_size([level], FG, grow)

    print_levels(grown_levels)

    print_perf()

def level_generate_forced(FG, SD, A, B):

    segment = ej_or_ejb_segment_forced(FG, SD, A, B)

    return Level([segment])

def print_levels(levels: list[Level]):
    i = 0

    for level in levels:
        i += 1
        log.debug("Level %i: \n %s\n\n", i, str(level))

def print_all_path_lists(FG: FlowGraphHandler):

    for U, V in FG.edges():
        obj = FG.get_edge_data(U, V)["object"]

        if (type(obj) == PathEdge):

            print_path_list(obj.TW)
            print_path_list(obj.OW)
            print_path_list(obj.PT)
            print_path_list(obj.NPT)

def print_path_list(PL: PathList):
    msg = str(PL)

    if (msg != ""):
        log.debug("paths: " + str(PL))

total_levels = 0

for i in range(0, 5):

    seed += 1
    total_levels += profile_test(test_growth, logging=True)

log.debug("Averege generated: %s of %s", (total_levels / 5), 22 )

#profile_test(lambda: test_growth_forced("industrial_1", "freezer_escape1"), logging=True)