#Author: Stack Man
#Date: 11/9/2026

#Categorize potential Source and Destination rooms
#Entrance, John, and Branch rooms

from json_objects import Room
from enums import RoomType, BranchType
from colors import WARNING, RESET
from level_objects import LevelSegment

class SourceDestinationHandler():
    def __init__ (self, E: list[Room], EB: list[Room], J: list[Room], JB: list[Room], BA: list[Room], BS: list[Room], BE: list[Room]
                  , WAR_START: Room, WAR_EXIT: Room, CTOP_START: Room, CTOP_EXIT: Room,
                  EBA: list[Room], EBS: list[Room], EBE: list[Room]):
        self.E = E
        self.EB = EB
        self.J = J
        self.JB = JB
        self.BA = BA
        self.BS = BS
        self.BE = BE
        self.WAR_START = WAR_START
        self.WAR_EXIT = WAR_EXIT
        self.CTOP_START = CTOP_START
        self.CTOP_EXIT = CTOP_EXIT
        self.EBA = EBA
        self.EBS = EBS
        self.EBE = EBE

    def remove_SD_in_segment(self, seg: LevelSegment):
        source = seg.start_room.room
        destination = seg.end_room.room

        self.remove_room_by_type(source)
        self.remove_room_by_type(destination)

    def remove_room_by_type(self, source: Room):
        match source.room_type:
            case RoomType.ENTRANCE:
                if (source.branch_type == BranchType.NONE):
                    self.remove_from(self.E, source)
                else:
                    self.remove_from(self.EB, source)
            case RoomType.JOHN:
                if (source.branch_type == BranchType.NONE):
                    self.remove_from(self.J, source)
                else:
                    self.remove_from(self.JB, source)
            case RoomType.BRANCH:
                match source.branch_type:
                    case BranchType.ANY | BranchType.FORCED_ANY:
                        self.remove_from(self.BA, source)
                    case BranchType.START | BranchType.FORCED_START:
                        self.remove_from(self.BS, source)
                    case BranchType.END | BranchType.FORCED_END:
                        self.remove_from(self.BE, source)
                    case BranchType.EXTRA_ANY:
                        self.remove_from(self.EBA, source)
                    case BranchType.EXTRA_START:
                        self.remove_from(self.EBS, source)
                    case BranchType.EXTRA_END:
                        self.remove_from(self.EBE, source)
                    case _:
                        raise NotImplementedError(f"SourceDestinationHandler() remove not implemented for type {source.branch_type}")

    def get_from_E_or_EB(self, name: str):
        return self.get_from(name, [self.E, self.EB])

    def get_from_J_or_JB(self, name: str):
        return self.get_from(name, [self.J, self.JB])

    def get_from(self, name: str, lists: list[list[Room]]):

        for L in lists:

            for x in L:
                if x.name == name:
                    L.remove(x)
                    return x

        raise LookupError(f"Did not find {name} in lists")

    def remove_from(self, list: list[Room], room: Room):
        try:
            list.remove(room)
        except Exception:
            pass

    def entrance_count(self):
        return len(self.E) + len(self.EB)

    def entrances(self):
        return self.iterate_over([self.E, self.EB])

    def branch_starts(self):
        return self.iterate_over([self.BS, self.BA])#, self.EBS, self.EBA])

    def branch_ends(self):
        #print(f"Branch Ends: iterating over BE {len(self.BE)} BA {len(self.BA)}")
        return self.iterate_over([self.BE, self.BA])#, self.EBE, self.EBA])

    def just_johns(self):
        return self.iterate_over([self.J])

    def john_branches(self):
        return self.iterate_over([self.JB])

    def iterate_over(self, lists):
        for L in lists:
            for l in L:
                yield l

    def copy(self):
        #only the lists themselves need to be unique
        #the Rooms within are just for reference
        return SourceDestinationHandler(self.E.copy(), self.EB.copy(), self.J.copy(), self.JB.copy(), self.BA.copy(), self.BS.copy(), self.BE.copy(),
                                        self.WAR_START, self.WAR_EXIT, self.CTOP_START, self.CTOP_EXIT,
                                        self.EBA.copy(), self.EBS.copy(), self.EBE.copy())


def get_source_destination_rooms(rooms: list[Room]):

    entrance = []
    john = []
    branch = []

    WS = Room("", [], [], False, False, False, False, False, False, False)
    WE = Room("", [], [], False, False, False, False, False, False, False)
    CS = Room("", [], [], False, False, False, False, False, False, False)
    CE = Room("", [], [], False, False, False, False, False, False, False)

    for room in rooms:

        match room.room_type:
            case RoomType.ENTRANCE:
                entrance.append(room)
            case RoomType.JOHN:
                john.append(room)
            case RoomType.BRANCH:
                branch.append(room)
            case RoomType.WAR_START:
                WS = room
            case RoomType.WAR_EXIT:
                WE = room
            case RoomType.CTOP_START:
                CS = room
            case RoomType.CTOP_EXIT:
                CE = room
            case RoomType.NORMAL:
                if (room.branch_type != BranchType.NONE):
                    branch.append(room)

    E, EB = branch_from_EJ(entrance)
    J, JB = branch_from_EJ(john)

    BA, BS, BE, EBA, EBS, EBE = branch_by_type(branch)

    return SourceDestinationHandler(E, EB, J, JB, BA, BS, BE, WS, WE, CS, CE, EBA, EBS, EBE)

def branch_from_EJ(rooms: list[Room]):

    normal = []
    branch = []

    for room in rooms:
        if room.branch_type == BranchType.NONE:
            normal.append(room)
        else:
            branch.append(room)

    return normal, branch

import logging as log

def branch_by_type(rooms: list[Room]):
    branch_any = []
    branch_start = []
    branch_end = []

    extra_any = []
    extra_start = []
    extra_end = []

    for room in rooms: 

        match room.branch_type:
            case BranchType.ANY:
                branch_any.append(room)
            case BranchType.START:
                branch_start.append(room)
            case BranchType.END:
                branch_end.append(room)
            case BranchType.FORCED_ANY:
                branch_any.append(room)
            case BranchType.FORCED_START:
                branch_start.append(room)
            case BranchType.FORCED_END:
                branch_end.append(room)
            case BranchType.EXTRA_ANY:
                extra_any.append(room)
            case BranchType.EXTRA_START:
                extra_start.append(room)
            case BranchType.EXTRA_END:
                extra_end.append(room)
            case _:
                log.debug("%s was not a branch type", room)

    return branch_any, branch_start, branch_end, extra_any, extra_start, extra_end

def has_more_than_one_branch_door(room: Room):
    i = 0
    
    for door in room.doors:
        if (door.branch):
            i +=1

        if i > 1:
            return True

    return False