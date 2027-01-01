#Author: Stack Man
#Date: 11/11/2026

#Utilize recursion to store context for each generated segment
#so that, in the event of a failed segment, we can step back
#and resume the previous segment generation from where we left off

#start (E/EB) > recursive branch/between branch (BS-BE or BE-BS)
#cap with J/JB when reached branch limit or when impossible to extend branch further

#every level of recursion creates a copy of SD/FG to avoid effecting
#the previous level of recursion in case of step back
#on cap with J/JB, return that recursion level's copy of SD/FG
#this copy will be used as the starting point for the next level generation

#1. level_generate_recursive.py: generate segments until branch limit reached or can't, then cap with J/JB
#2. level_segment_generator.py: iterators that return segments of a certain type
#3. level_bridge.py: attempts to bridge two rooms together, selecting some combination of paths in S and D to bridge with
#4. level_room_path_generator.py: iterators that return every valid path selection for a room, used by level_bridge to try different bridges
#5. level_get_traversal.py: with two room paths (source and destination), get an edge traversal that connects them
#6. level_select_rooms.py: with the traversal, choose rooms to fufill the paths selected

from json_source_destination import SourceDestinationHandler

from json_objects import Room
from enums import TraversalType
from level_objects import LevelSegment, Level, TwowaySegment, BranchSegment, BranchRoomPath
from graph_create import FlowGraphHandler

from level_segment_generator import  entrance_or_entrance_branch_segments, branch_segments, john_segment, john_branch_segment, between_branch_segments, ej_or_ejb_segment, oneway_segment
from level_clean_replenish import clean_segment, replenish_segment, clean_extra_branches_in_levels_from_SD_then_add_to_SD, clean_extra_branches_from_FG, replenish_extra_branches_to_FG

from perf_counter import PerfType, start_perf, end_perf, print_perf_type
import logging as log
from colors import ERROR, RESET, CONTINUE, FAIL, CAUTION

from settings import JSON_USE_EXTRA_BRANCHES

from level_randomize import randomize_FG_deterministic, randomize_SD

import copy

#TODO: min branch count should be a configurable parameter
#STARTING min branch count, we increase this if we fail to cap with the current amount
MIN_BRANCH_COUNT = 1
MAX_BRANCH_COUNT = 2

def generate_oneway_level(start: Room, stop: Room, traversal_type: TraversalType, FG:FlowGraphHandler):

    if start.name == "" or stop.name == "":
        log.warning("OW level not parsed for gen")
        return []

    try:
        segments = generate_level_oneway(FG, start, stop, traversal_type)
        log.debug("Generated OW level between %s and %s", start, stop)
        return [Level(segments, FG)]
    except RuntimeError:
        log.warning("Failed to generate OW between %s and %s", start, stop)
        return []
    
    

def generate_levels_recursive_all(SD: SourceDestinationHandler, FG: FlowGraphHandler, max_levels: int, repeat_rooms: bool):
    levels = []
    
    level_count = SD.entrance_count()
    levels_generated = 0

    current_SD = SD

    #priotizie CTOP since its essential for completing the game
    #and WAR since its harder to generate

    
    
    

    #Assume that we only care about doing it first if the level count is >= 21
    if (max_levels >= 21):

        copied_FG = FG

        if (repeat_rooms):
            copied_FG = copy.deepcopy(FG)

        ctop_levels = generate_oneway_level(SD.CTOP_START, SD.CTOP_EXIT, TraversalType.PIZZATIME, FG)
        log.info("Generated CTOP")

        levels.extend(ctop_levels)

        if (repeat_rooms):
            FG = copied_FG
            randomize_FG_deterministic(FG)
            copied_FG = copy.deepcopy(FG)

        war_levels = generate_oneway_level(SD.WAR_START, SD.WAR_EXIT, TraversalType.NOTPIZZATIME, FG)
        log.info("Generated WAR")
        levels.extend(war_levels)

        if (repeat_rooms):
            copied_FG = copy.deepcopy(FG)
            randomize_FG_deterministic(FG)

        levels_generated += len(ctop_levels) + len(war_levels)

    #stored failed E to BS or EB to BE room pairs
    #so that we never try them again
    #because they're the first segment of a level,
    #step backs will NEVER resupply with traversals that will
    #make them possible again
    first_pass_failed_pairs :  set[tuple[Room, Room]] = set()

    first_pass_levels, first_pass_generated, first_pass_SD = level_loop(
        level_count, 0, current_SD, FG, first_pass_failed_pairs, 
        max_levels, 
        repeat_rooms)
    
    levels.extend(first_pass_levels)
    levels_generated += first_pass_generated

    #if (not repeat_rooms):
    current_SD = first_pass_SD

    #generate more if using that setting
    #and we didn't generate all available in fisrt pass
    #and we didn't reach max levels in first pass
    if (JSON_USE_EXTRA_BRANCHES and first_pass_generated < level_count and levels_generated < max_levels):
        log.debug("Generating levels using extra branches")
        
        #Clean up SD's Extra Branches with rooms consumed by levels
        extra_filled_SD = clean_extra_branches_in_levels_from_SD_then_add_to_SD(levels, first_pass_SD)

        for BL in [extra_filled_SD.BA, extra_filled_SD.BE, extra_filled_SD.BS]:
            for B in BL:
                log.debug("Branches remaining: %s", B)

        #remove extra branches from FG so we dont use them during generation
        extra_rooms = []
        extra_rooms.extend(extra_filled_SD.EBA)
        extra_rooms.extend(extra_filled_SD.EBS)
        extra_rooms.extend(extra_filled_SD.EBE)

        #only need rooms because paths hold an edge reference
        clean_extra_branches_from_FG(extra_rooms)

        #then try generating again to finish failed levels
        #use new failed pairs because they may succeed now with
        #the extra branches
        second_pass_failed_pairs :  set[tuple[Room, Room]] = set()

        second_pass_levels, second_pass_generated, second_pass_SD = level_loop(
            level_count, first_pass_generated, extra_filled_SD, FG, second_pass_failed_pairs, 
            max_levels - levels_generated, 
            repeat_rooms)
        
        levels.extend(second_pass_levels)
        levels_generated += second_pass_generated

        remaining_rooms = []
        remaining_rooms.extend(second_pass_SD.BA)
        remaining_rooms.extend(second_pass_SD.BE)
        remaining_rooms.extend(second_pass_SD.BS)

        #now replenish non consumed SDs to the FG
        #need to do this for growth
        replenish_extra_branches_to_FG(remaining_rooms)

        #if (not repeat_rooms):
        current_SD = second_pass_SD

    log.debug("Generated %i levels of %i", levels_generated, level_count + 2)

    return levels, current_SD, FG

#max_levels is the max amount we're allowed to generate in this loop
def level_loop(level_count: int, start_count: int, SD: SourceDestinationHandler, FG: FlowGraphHandler, failed_pairs, max_levels: int, repeat_rooms: bool):
    i = start_count
    gen = 0
    levels = []

    try:
        while i < level_count and i < max_levels: 
            start_perf(PerfType.GEN)

            copied_FG = FG

            #If repeat_rooms, copy and replace
            #The FG between levels so it
            #is fully replenished but still drains
            #during generation
            if (repeat_rooms):
                copied_FG = copy.deepcopy(FG)

            segments, new_SD = generate_level_recursive_start(SD, FG, failed_pairs)

            #only ever generate 1 tutorial, never both
            if (segments[0].start_room.room.name == "tower_tutorial1"):
                for E in SD.EB:
                    if (E.name == "tower_tutorial1N"):
                        SD.EB.remove(E)
                        break
            elif (segments[0].start_room.room.name == "tower_tutorial1N"):
                for E in SD.EB:
                    if (E.name == "tower_tutorial1N"):
                        SD.EB.remove(E)
                        break

            #Store a ref to the used FG in the level
            #this is used during growth IF repeat_rooms is true
            level = Level(segments=segments, personal_FG=FG)

            log.info("Generated Level %s", segments[0].start_room.room.name)
            levels.append(level)
            i += 1
            gen += 1

            time = end_perf(PerfType.GEN)
            print_perf_type(PerfType.GEN)
            log.debug(" %i in (%s)\n", i, time)#, level)

            #if (not repeat_rooms):
            SD = new_SD
            if ( repeat_rooms):
                FG = copied_FG
                randomize_FG_deterministic(FG)
                randomize_SD(SD)

    except RuntimeError as e:
        end_perf(PerfType.GEN)
        pass

    return levels, gen, SD

def generate_level_recursive_start(SD: SourceDestinationHandler, FG: FlowGraphHandler, failed_pairs: set[tuple[Room, Room]]):
    log.debug("START")

    if (len(SD.J) <= 0 and len(SD.JB) <= 0):
        log.debug("%sOut of J and JB%s", ERROR, RESET)
        raise RuntimeError(f"No J or JB to build to")
    else:
        log.debug("%sJs left: %i, JBs left: %i%s", CAUTION, len(SD.J), len(SD.JB), RESET)
        log.debug("%sEs left: %i, EBs left: %i%s", CAUTION, len(SD.E), len(SD.EB), RESET)
        log.debug("%sBSs left: %i, BEs left: %i, BAs left:%i%s", CAUTION, len(SD.BS), len(SD.BE), len(SD.BA), RESET)
        log.debug("%sEBSs left: %i, EBEs left: %i, EBAs left:%i%s", CAUTION, len(SD.EBS), len(SD.EBE), len(SD.EBA), RESET)
    
    try:
        for entrance_segment in entrance_or_entrance_branch_segments(SD, FG, failed_pairs):

            log.debug("%sTRY entrance_segment: %s to %s%s", CONTINUE, entrance_segment.start_room, entrance_segment.end_room, RESET)

            s = entrance_segment.start_room
            e = entrance_segment.end_room

            if (type(s) == BranchRoomPath and type(e) == BranchRoomPath):
               
                log.debug("%sTRY entrance_segment: %s B: %s NPT: %s PT: %s to %s B: %s NPT: %s PT: %s %s", CONTINUE, 
                                      s, s.branch_door, s.npt, s.pt,
                                      e, e.branch_door, e.npt, e.pt, RESET)

            clean_segment(FG, entrance_segment)

            log.debug("Finish Clean of E")
            
            if (type(entrance_segment) == TwowaySegment):
                log.debug("Continue seg as E")

                #if rest of segments generate from this seg, extend and return
                try:
                    #entrance was Twoway, so continue gen with Branch
                    log.debug("About to try generate_level_recursive_branch")
                    next_segments, new_SD = generate_level_recursive_branch(SD, FG, last_segment=entrance_segment, branch_count=0, min_branch_count=MIN_BRANCH_COUNT)
                    segments = [entrance_segment]
                    segments.extend(next_segments)

                    return segments, new_SD #continued recursive, return the terminating code's copy of SD

                #if gen fails, it throws, catch and try next entrance seg
                except RuntimeError as e:
                    log.debug("Failed seg as E: %s", e)
                    pass

            else: #entrance is BranchSegment
                log.debug("Continue seg as EB")

                try:
                    #entrance was Branch so continue gen with Twoway
                    #start with 1 branch count
                    next_segments, new_SD = generate_level_recursive_between_branch(SD, FG, last_segment=entrance_segment, branch_count=1, min_branch_count=MIN_BRANCH_COUNT)
                    segments = [entrance_segment]
                    segments.extend(next_segments)

                    return segments, new_SD #continued recursive, return the terminating code's copy of SD
                
                #if gen fails, it throws, catch and try next entrance seg
                except RuntimeError as e:
                    log.debug("Failed seg as EB: %s", e)
                    pass

            log.debug("%sDUMP entrance_segment: %s to %s%s", FAIL, entrance_segment.start_room, entrance_segment.end_room, RESET)
            replenish_segment(FG, entrance_segment)
            log.debug("Finish DUMP of E")
            
        #total failure, try connecting any E or EB to any J or JB directly
        #this is the only combination not tried
    
    except RuntimeError as e:

        log.debug("Failed E Seg beacuse %s", e)
        
        pass

    try:
        log.debug("TRY immediate E to J")
        
        segments: list[TwowaySegment|BranchSegment] = []
        segment = ej_or_ejb_segment(SD, FG, failed_pairs)
        segments.append(segment)

        SD.remove_SD_in_segment(segment)
        clean_segment(FG, segment)

        log.debug("%sE to J: %s to %s%s", CONTINUE, segment.start_room, segment.end_room, RESET)

        return segments, SD #terminate, return this copy of SD
    except RuntimeError as e:
        pass
    

    raise RuntimeError(f"Failed to generate any level")

#alternate between branch and between branch until target branch count is reached
#or we are forced to end with J or JB
def generate_level_recursive_branch(SD: SourceDestinationHandler, FG: FlowGraphHandler, last_segment: LevelSegment, branch_count: int, min_branch_count: int):
    #guarantee that any recursive call has its own SD and FG
    #we make copies so that, should this recursive call step back,
    #we can immediately revert to the previous SD and FG

    #custom copy() copies only deep enough for our purposes
    SD = SD.copy() 

    #Texclude the source and destination rooms from last segment from the SD
    SD.remove_SD_in_segment(last_segment)

    segments = []

    if (type(last_segment.end_room) == BranchRoomPath):
        try:
            can_end_with_JB = len(SD.JB) > 0
            can_end_with_J = len(SD.J) > 0
            
            if (branch_count >= min_branch_count and can_end_with_JB):
                log.debug("%sSKIP branch gen, go directly to JB%s", CAUTION, RESET)
                raise RuntimeError(f"Skip branch gen to end with JB")
            
            branch_count += 1



            for branch_segment in branch_segments(SD, FG, last_segment.end_room):

                log.debug("%sTRY branch_segment: %s to %s%s", CONTINUE, branch_segment.start_room, branch_segment.end_room, RESET)
                clean_segment(FG, branch_segment)

                tried_J = False
                
                #At desired branch count, try cap with J
                if (branch_count >= min_branch_count and can_end_with_J):
                    tried_J = True

                    try:
                        return try_cap_with_J_branch(SD, FG, branch_segment=branch_segment)
                    except RuntimeError as e:
                        log.debug("%sNo J from BE (MIN BRANCH)%s", FAIL, RESET)

                        #failed J with curent branch count, continue branch gen
                        min_branch_count += 1

                        if (min_branch_count > MAX_BRANCH_COUNT):
                            min_branch_count = MAX_BRANCH_COUNT

                        pass



                #check in case target branch count was not actually increased
                if (branch_count < min_branch_count or not can_end_with_J):
                    #Failed to cap with J or not at desired branch count
                    try:
                        next_segments, new_SD = generate_level_recursive_between_branch(SD, FG, last_segment=branch_segment, branch_count=branch_count, min_branch_count=min_branch_count)
                        segments = []
                        segments.append(branch_segment)
                        segments.extend(next_segments)

                        return segments, new_SD
                    except RuntimeError as e:

                        if (not tried_J):
                            try:
                                return try_cap_with_J_branch(SD, FG, branch_segment=branch_segment)
                            except RuntimeError as e:
                                log.debug("%sNo J from BE (MAX BRANCH)%s", FAIL, RESET)
                                pass
                else:
                    log.debug("max branch but failed J")
                    

                log.debug("%sDUMP branch_segment: %s to %s%s", FAIL, branch_segment.start_room, branch_segment.end_room, RESET)
                replenish_segment(FG, branch_segment)

            log.debug("failed to continue from any branch_segment")
            raise RuntimeError(f"Failed to gen non JB branch from {last_segment.end_room.room}")

        except RuntimeError as e:

            #could not increase branch count, try capping with JB
            #assume that between branch would have attempted to cap a branch with J before raising an error
            try:
                log.debug("Try BS to JB")

                
                segment = john_branch_segment(SD, FG, last_segment.end_room)

                SD.remove_SD_in_segment(segment)
                clean_segment(FG, segment)

                log.debug("%sBS to JB: %s to %s%s", CONTINUE, segment.start_room, segment.end_room, RESET)

                return [segment], SD #terminate, return this copy of SD
            except RuntimeError as e:
                pass

    else:
        raise ValueError(f"last_segment was not BranchRoomPath")

    log.debug("%sFAILED BRANCH AFTER %s to %s%s", FAIL, last_segment.start_room, last_segment.end_room, RESET)
    raise RuntimeError(f"{ERROR}Failed to generate Branch Segment{RESET}")

def try_cap_with_J_branch(SD: SourceDestinationHandler, FG: FlowGraphHandler, branch_segment: BranchSegment):
    segment = john_segment(SD, FG, branch_segment.end_room)

    SD.remove_SD_in_segment(segment)
    clean_segment(FG, segment)
    
    log.debug("%sJ from BE: %s to %s%s", CONTINUE, segment.start_room, segment.end_room, RESET) 
    
    return [branch_segment, segment], SD #terminate, return this copy of SD

def generate_level_recursive_between_branch(SD: SourceDestinationHandler, FG: FlowGraphHandler, last_segment: LevelSegment, branch_count: int, min_branch_count: int):
    SD = SD.copy() 
    SD.remove_SD_in_segment(last_segment)

    segments = []

    #typecast end room to BranchRoomPath
    #check branch count again in case we want to immediately add a john
    #but go ahead anyways if we cant end with J

    can_end_with_J = len(SD.J) > 0

    if (type(last_segment.end_room) == BranchRoomPath and (branch_count < min_branch_count or not can_end_with_J)):
        for between_branch_segment in between_branch_segments(SD, FG, last_segment.end_room):

            log.debug("%sTRY TW: %s to %s%s", CONTINUE, between_branch_segment.start_room, between_branch_segment.end_room, RESET)
            clean_segment(FG, between_branch_segment)
            
            try: 
                next_segments, new_SD = generate_level_recursive_branch(SD, FG, last_segment=between_branch_segment, branch_count=branch_count,min_branch_count=min_branch_count)
                segments = []
                segments.append(between_branch_segment)
                segments.extend(next_segments)

                return segments, new_SD
            except RuntimeError as e:
                pass

            log.debug("%sDUMP TW: %s to %s%s", FAIL, between_branch_segment.start_room, between_branch_segment.end_room, RESET)
            replenish_segment(FG, between_branch_segment)

        log.debug("failed to continue from any between_branch_segment")
    else:
        pass

    #could not increase branch count, try capping with J
    try:

        log.debug("Try BE to J")
        
        segment = john_segment(SD, FG, last_segment.end_room)
        SD.remove_SD_in_segment(segment)
        
        log.debug("%sBE to J: %s to %s%s", CONTINUE, segment.start_room, segment.end_room, RESET)
        clean_segment(FG, segment)

        return [segment], SD #terminate, return this copy of SD
    except RuntimeError as e:

        log.debug("No BE to J")
        pass

    log.debug("%sFAILED TW AFTER %s to %s%s", CONTINUE, last_segment.start_room, last_segment.end_room, RESET)
    raise RuntimeError(f"{ERROR}Failed to generate Between Branch Segment{RESET}")

def generate_level_oneway(FG: FlowGraphHandler, start: Room, exit: Room, traversal_type: TraversalType):
    segment = oneway_segment(FG, start, exit, traversal_type)
    clean_segment(FG, segment)

    segments: list[BranchSegment|TwowaySegment] = []

    segments.append(segment)

    return segments