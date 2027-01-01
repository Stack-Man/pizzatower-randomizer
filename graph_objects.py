#Author: Stack Man
#Date: 11/1/2026

#Class structure to use as nodes pr edges in an nx graph to store information about the node or edge

from enums import DoorType, DoorDir, StartExitType, TraversalType, PathTime, ExceptionType
from json_objects import Path

from colors import ERROR, RESET, WARNING, CONTINUE

import copy

#__eq__ implementations compare cached hashes if possible
#hashes are already hashes of the otherwise compared attributes
#so comparison is equivalent

#deepcopy implementations allow copying of FG during generation/growth to reset the state between levels
#if repeat_rooms is on

class Node():
    def __init__(self, se_type: StartExitType):

        self.se_type = se_type #helps enforce a movement direction from path edge to transition edge

        #Dictionary of lists, for each destination DoorNode, hold a list of EdgeTraversals
        self.steps : dict[DoorNode | CombinedDoorNode, list[EdgeTraversal]] = {}
        
        #helper dicts for Flow algorithm
        self.next_steps : dict[DoorNode | CombinedDoorNode, list[EdgeTraversal]] = {}
        self.last_steps : dict[DoorNode | CombinedDoorNode, list[EdgeTraversal]] = {}

        #helper bool for graph_collapse.py
        self.combined = False

        #helpers for graph_collapse.py
        self.parents = []
        self.children = []

    def __deepcopy__(self, memo):
        # Check whether this object has already been copied
        if id(self) in memo:
            return memo[id(self)]

        # Create an uninitialized Node
        new_node = self.__class__.__new__(self.__class__)

        # Copy attributes needed for hashing FIRST
        new_node.se_type = copy.deepcopy(self.se_type, memo)

        # Register the new object before recursively copying anything else
        memo[id(self)] = new_node

        # Now copy the remaining attributes
        new_node.steps = copy.deepcopy(self.steps, memo)
        new_node.next_steps = copy.deepcopy(self.next_steps, memo)
        new_node.last_steps = copy.deepcopy(self.last_steps, memo)

        new_node.combined = copy.deepcopy(self.combined, memo)
        new_node.parents = copy.deepcopy(self.parents, memo)
        new_node.children = copy.deepcopy(self.children, memo)

        return new_node

class DoorNode(Node):
    def __init__(self, door_type: DoorType, door_dir: DoorDir, se_type: StartExitType):
        super().__init__(se_type)

        self.door_type = door_type
        self.door_dir = door_dir

        #cache hash to avoid rehashing since types are immutable
        self._hash = hash((self.door_type, self.door_dir, self.se_type))

        #used to sort non-deterministic dicts or sets for
        #consistent, deternimistic iteration between runs
        #don't use ._hash because its non determinsitic between
        #runs without set PYTHONHASHSEED (string is guaranteed consistent)
        self.unique_id = str(door_type.value) + str(door_dir.value) + str(se_type.value)

    def __eq__(self, other):
        return self._hash == other._hash

    def __hash__(self):

        if (not hasattr(self, "_hash")):
            self._hash = hash((self.door_type, self.door_dir, self.se_type))   
        
        return self._hash 

    def __str__(self):
        return str(self.door_type.value) + " " + str(self.door_dir.value) + " " + str(self.se_type.value)

    def __contains__(self, item):
        return item == self

    def __deepcopy__(self, memo):
        if id(self) in memo:
            return memo[id(self)]

        new_node = self.__class__.__new__(self.__class__)

        # Initialize attributes required for hashing
        new_node.door_type = copy.deepcopy(self.door_type, memo)
        new_node.door_dir = copy.deepcopy(self.door_dir, memo)
        new_node.se_type = copy.deepcopy(self.se_type, memo)

        new_node._hash = hash((
            new_node.door_type,
            new_node.door_dir,
            new_node.se_type
        ))

        new_node.unique_id = self.unique_id

        # Register before copying dictionaries
        memo[id(self)] = new_node

        # Copy Node attributes
        new_node.steps = copy.deepcopy(self.steps, memo)
        new_node.next_steps = copy.deepcopy(self.next_steps, memo)
        new_node.last_steps = copy.deepcopy(self.last_steps, memo)

        new_node.combined = self.combined
        new_node.parents = copy.deepcopy(self.parents, memo)
        new_node.children = copy.deepcopy(self.children, memo)

        return new_node

class CombinedDoorNode(Node):
    def __init__(self, nodes: list[DoorNode], se_type: StartExitType):
        super().__init__(se_type)

        self.nodes = sorted(nodes, key=lambda x:x.unique_id)

        #cache hash to avoid rehashing since types are immutable
        self._hash = hash(tuple(hash(node) for node in self.nodes))

        id = ""

        for n in nodes:
            id += n.unique_id

        #used to sort non-deterministic dicts or sets for
        #consistent, deternimistic iteration between runs
        self.unique_id = id
            

    def __eq__(self, other):
        return self._hash == other._hash       

    #combine the hash results of the list into a single tuple and hash that
    def __hash__(self):

        if (not hasattr(self, "_hash")):
            self._hash = hash(tuple(hash(node) for node in self.nodes))
        
        return self._hash

    def __str__(self):
        msg = "("

        for node in self.nodes:
            msg += ", " + str(node)

        return msg + ")"

    def __contains__(self, item):
        return item in self.nodes

    def __deepcopy__(self, memo):
        if id(self) in memo:
            return memo[id(self)]

        new_node = self.__class__.__new__(self.__class__)

        # Initialize se_type
        new_node.se_type = copy.deepcopy(self.se_type, memo)

        # Register before recursively copying nodes
        memo[id(self)] = new_node

        # Copy constituent DoorNodes
        new_node.nodes = copy.deepcopy(self.nodes, memo)

        # Now all constituent nodes should be hashable
        new_node._hash = hash(tuple(hash(node) for node in new_node.nodes))

        new_node.unique_id = self.unique_id

        # Copy remaining Node attributes
        new_node.steps = copy.deepcopy(self.steps, memo)
        new_node.next_steps = copy.deepcopy(self.next_steps, memo)
        new_node.last_steps = copy.deepcopy(self.last_steps, memo)

        new_node.combined = self.combined
        new_node.parents = copy.deepcopy(self.parents, memo)
        new_node.children = copy.deepcopy(self.children, memo)

        return new_node



class Edge():
    def __init__(self, start_node: DoorNode | CombinedDoorNode, end_node: DoorNode | CombinedDoorNode):
        self.start_node = start_node
        self.end_node = end_node
        self.combined = False

    def __eq__(self, other):
            return self.start_node == other.start_node and self.end_node == other.end_node
    
    def __hash__(self):
        return hash((self.start_node, self.end_node))

    def __str__(self):
        return str(self.start_node) + "--" + str(self.end_node)

#Manage DB and non DB lists of a traversal type in a single structure
class PathList():
    def __init__(self, P: list[Path]):
        self.NDB : list[Path] = []
        self.DB : list[Path] = []

        for p in P:
            if (p.is_double_bookable):
                self.DB.append(p)
            else:
                self.NDB.append(p)

    def __str__(self):
        msg = ""
        
        for NDB in self.NDB:
            msg += f"\n NDB: {NDB.room_name} {NDB} {NDB.edge}"

        for DB in self.DB:
            msg += f"\n DB: {DB.room_name} {DB} {DB.edge}"

        return msg

    def extend_path(self, other):

        self.NDB.extend(other.NDB)
        self.DB.extend(other.DB)

    def __iter__(self):
        for p in self.NDB:
            yield p

        for p in self.DB:
            yield p

    def remove_path(self, path: Path):

        #DB = has at least one DB path
        was_DB = len(self.DB) != 0
        
        try:
            self.NDB.remove(path)
        except Exception as e:
            pass

        try:
            self.DB.remove(path)
        except Exception as e:
            pass

        #If was DB, then part of BG and must update
        #even if that DB path was removed
        return was_DB

    def add_path(self, path: Path):
        if (path.is_double_bookable and path not in self.DB):
            self.DB.append(path)
            
        elif path not in self.NDB:
            self.NDB.append(path)

        #Either became DB or was already DB
        return len(self.DB) > 0

    def is_double_bookable(self):
        return len(self.DB) > 0 
        #we now allow edges containing NDB to be added to BG
        #just to ensure we avoid impossible bookings during matching and assignment
        #return len(self.DB) > 0 and len(self.NDB) == 0

    def __len__(self):
        return len(self.NDB) + len(self.DB)

class PathEdge(Edge):
    def __init__(self, start_node: DoorNode | CombinedDoorNode, end_node:  DoorNode | CombinedDoorNode):
        super().__init__(start_node, end_node)

        if (start_node.se_type is not StartExitType.START or end_node.se_type is not StartExitType.EXIT):
            log.error(f"{ERROR} ERROR: Path Edge {start_node} to {end_node} is not START to EXIT {RESET}")

        #four categories ensures no path appears in more than one list
        #while also allowing each traversal type to exclude invalid rooms
        #TW : TWANY only
        #NPT: NPT or OWANY
        #PT : PT or OWANY

        #Maintain two separate lists for DB and non DB paths so we can
        #quickly access and check the count of each. Use PathList to maintain those lists

        self.TW = PathList([])
        self.OW = PathList([])
        self.NPT = PathList([])
        self.PT = PathList([])

        self._hash = hash((self.start_node, self.end_node))

        #used to sort non-deterministic dicts or sets for
        #consistent, deternimistic iteration between runs
        #see DoorNode for more info        
        self.unique_id = start_node.unique_id + "," + end_node.unique_id

    def stats(self, traversal_type: TraversalType):

        msg = "\n"

        PLs = self.get_path_lists(traversal_type)

        msg += f"{str(traversal_type)}:\n"

        for PL in PLs:

            msg += f"NDB: {len(PL.NDB)}\n"
            msg += f"DB: {len(PL.DB)}\n"

        return msg

    def get_path_lists(self, traversal_type: TraversalType):
        match traversal_type:
            case TraversalType.ANY:
                return [self.TW]
            case TraversalType.NOTPIZZATIME:
                return [self.NPT, self.OW, self.TW]
            case TraversalType.PIZZATIME:
                return [self.PT, self.OW, self.TW]
            case TraversalType.OW:
                return [self.OW, self.TW]
            case _:
                raise NotImplementedError(f"select_rooms_from_matching not implemented for {traversal_type}")

    #edge must have at least one path valid for the traversal type to be used
    def has_zero(self, traversal_type: TraversalType):
        match traversal_type:
            case TraversalType.ANY:
                return len(self.TW) <= 0
            case TraversalType.NOTPIZZATIME:
                return len(self.NPT) <= 0 and len(self.OW) <= 0 and len(self.TW) <= 0
            case TraversalType.PIZZATIME:
                return len(self.PT) <= 0 and len(self.OW) <= 0 and len(self.TW) <= 0
            case TraversalType.OW:
                return len(self.OW) <=0 and len(self.TW) <= 0

    def count_DB(self, paths: list[Path]):
        db = 0
        notDB = 0

        for p in paths:
            if not p.is_double_bookable:
                notDB += 1
            else:
                db += 1

        return db, notDB
    
    def set_paths(self, TW: list[Path], OW: list[Path], PT: list[Path], NPT: list[Path]):
        self.TW = PathList(TW)
        self.OW = PathList(OW)
        self.PT = PathList(PT)
        self.NPT = PathList(NPT)

        lists = [TW, OW, PT, NPT]

        #store ref to edge in each path
        #to quickly flush out DB paths when a DB room is consumed
        for list in lists:
            for path in list:
                #avoid using path that is only meant as a branch path
                if (not path.exception_type == ExceptionType.BADLANDS_5A_B and not path.exception_type != ExceptionType.TRICKYTREAT_6_A):
                    path.edge = self

    def remove_path_from_edge(self, path: Path):
        lists = [self.TW, self.OW, self.PT, self.NPT]

        depleted = False

        for pl in lists:
            pl_depleted = pl.remove_path(path)
            depleted = depleted or pl_depleted

        return depleted

    def add_path_to_edge(self, path: Path):
        replenished = False
        
        if (path.get_path_time() == PathTime.BOTH):
            if (not path.oneway):
                replenished = self.TW.add_path(path)
            else:
                replenished = self.OW.add_path(path)
        elif (path.get_path_time() == PathTime.NOTPIZZATIME):
            replenished = self.NPT.add_path(path)
        else:
            replenished = self.PT.add_path(path)

        return replenished
    
    def get_DB_paths(self, P: list[Path]):
        p_NDB = []
        p_DB = []

        for p in P:
            if (p.is_double_bookable):
                p_DB.append(p)
            else:
                p_NDB.append(p)

        return p_NDB, p_DB

    def __eq__(self, other):
        return self._hash == other._hash #self.start_node == other.start_node and self.end_node == other.end_node

    def __hash__(self):
        return self._hash

import logging as log

class TransitionEdge(Edge):
    def __init__(self, start_node: DoorNode | CombinedDoorNode, end_node:  DoorNode | CombinedDoorNode):
        super().__init__(start_node, end_node)

        if (start_node.se_type is not StartExitType.EXIT or end_node.se_type is not StartExitType.START):
            log.error(f"{ERROR} ERROR: Transition Edge {start_node} to {end_node} is not EXIT to START {RESET}")

        self._hash = hash((self.start_node, self.end_node))

    def __eq__(self, other):
        return self._hash == other._hash #return self.start_node == other.start_node and self.end_node == other.end_node
        
    def __hash__(self):
        return  self._hash

#Author: Stack Man
#Date: 11/23/2026

#Custom bipartite graph implemention using adjaceny dicts to avoid
#overhead costs of networkx graphs when we process impossible bookings
#(typically 3k - 12k updates per selection, so minor overhead costs are significant)

#used to shuffle sorted groups in matching to reduce sorted bias
import random

class BipartiteGraph():
    def __init__(self, id: str):
        #Two sets in the bipartite graph
        #Edge Nodes: Represent an edge in a traversal
        #Room Nodes: Represent a room, ID is room name
        #Edges from Edge show which rooms can be assigned to it

        #use adjacent dicts with sets to prevent redundant edges
        self.edge_nodes : dict[PathEdge, set[str]] = {}
        self.room_nodes : dict[str, set[PathEdge]] = {}
        self.matching : dict[PathEdge, str] = {}

        self.previous : None | BipartiteGraph = None

        self.id = id

    def __contains__(self, item):
        return item in self.edge_nodes

    #When extending an EdgeTraversal into a new one
    #we need to make copies of its current BGs
    #a shallow copy is all that is needed, the insides should
    #reference the same PathEdge objects
    def copy(self):
        copy = BipartiteGraph(self.id)

        copy.edge_nodes = self.edge_nodes.copy()
        copy.room_nodes = self.room_nodes.copy()
        copy.matching = self.matching.copy()

        return copy

    #add edge only if DB, for initial construction of EdgeTraverals
    def add_edge_if_DB(self, edge: PathEdge, path_lists: list[PathList]):
        #start_perf(PerfType.BGCOPY)

        has_at_least_one_path = False
        has_at_least_one_DB_PL = False
                
        for PL in path_lists:

            #skip empty lists
            #they should not effect DB status
            if (len(PL) == 0):
                continue

            #if all lists are empty, invalid
            has_at_least_one_path = True

            if PL.is_double_bookable():
                has_at_least_one_DB_PL = True

            #one PL in edge not having DB does not prohibit it from possibly
            #double booking another edge in the BG
            #with antoher PL
            #if not PL.is_double_bookable():
                #end_perf(PerfType.BGCOPY)
                #return False #Failed to ADD, edge must be DB

        if (not has_at_least_one_path):
            #end_perf(PerfType.BGCOPY)
            return False #Failed to ADD, edge must have at least one path

        if (not has_at_least_one_DB_PL):
            return False #Failed to ADD, edge cannot possibly DB another edge (0 total DB paths)

        self.add_edge(edge, path_lists)

        #end_perf(PerfType.BGCOPY)

        return True

    def add_edge(self, edge: PathEdge, path_lists: list[PathList]):
        if (edge in self.edge_nodes):
            raise LookupError(f"Tried to ADD {edge} already in BG")

        self.edge_nodes.setdefault(edge, set())

        Rs = self.get_room_names(path_lists)
        
        #set up adjacencies
        #all Rs to E
        #and E to each R
        #set and dict automatically handles duplicates

        for R in Rs:
            self.edge_nodes[edge].add(R)

            self.room_nodes.setdefault(R, set())
            self.room_nodes[R].add(edge)

    def remove_edge(self, edge: PathEdge):
        if (edge not in self.edge_nodes):
            raise LookupError(f"Tried to REMOVE {edge} NOT in BG")

        #simply remove the edge from the matching
        try:
            self.matching.pop(edge)
        except:
            pass

        Rs = self.edge_nodes[edge]

        #We can leave isolated R nodes without issue
        for R in Rs:
            if R in self.room_nodes and edge in self.room_nodes[R]:
                self.room_nodes[R].remove(edge)

        #for R in self.room_nodes:
            #if edge in self.room_nodes[R]:
                #self.room_nodes[R].remove(edge)

        self.edge_nodes.pop(edge)

    def update_edge(self, edge: PathEdge, path_lists: list[PathList]):
        if (edge not in self.edge_nodes):
            raise LookupError(f"Tried to UPDATE {edge} not in BG")

        prev_Rs : set[str] = self.edge_nodes[edge]
        to_remove : set[str] = set()

        Rs = self.get_room_names(path_lists)

        #remove edge from R not in edge anymore
        for R in prev_Rs:
            if R not in Rs:
                to_remove.add(R)

        #remove from edge any R not in Rs
        for R in to_remove:
            try:
                self.edge_nodes[edge].remove(R)

                #remove edge from R
                if R in self.room_nodes:
                    self.room_nodes[R].remove(edge) #allow each edge to remove R itself, 

            except Exception as e:
                continue
                
        #add Rs to edge and edge to each R
        for R in Rs:
            self.edge_nodes[edge].add(R)
            self.room_nodes.setdefault(R, set())
            self.room_nodes[R].add(edge)

        #if the orgiginally matched room is no longer in
        #edge, remove that matching
        try:
            if self.matching[edge] not in Rs:
                self.matching.pop(edge)
        except:
            pass
        
    def get_room_names(self, path_lists: list[PathList]):

        #prevent duplicate names with a set
        names : set[str] = set()

        for PL in path_lists:

            #add from DB or NDB
            #the matching will take care of 
            #assignment and all edges are
            #added to the BG as long as they have
            #at least 1 DB path

            #exclude paths that are exceptions
            #because those are ONLY for branch paths

            for P in PL.DB:
                if (P.exception_type == ExceptionType.NONE):
                    names.add(P.room_name)
            for P in PL.NDB:
                if (P.exception_type == ExceptionType.NONE):
                    names.add(P.room_name)

        return names

    def check_for_valid_matching(self, debug = False):
        # Matchings in both directions
        # start with the previous matching before edge was added
        # algorithm will automatically reassign or assign unassigned edges
        # using prev matching as a start works well
        # in edge remove/update we remove/may remove the matching if it is no longer valid
        if (debug):
            log.debug("Initial Matching %s of %s:", self.id, len(self.edge_nodes))

            for E, R in self.matching.items():
                log.debug("%s to %s", E, R)

        E_match : dict[PathEdge, str] = self.matching
        R_match : dict[str, PathEdge] = {}

        #reverse dict for R_match
        for K, V in E_match.items():
            R_match[V] = K

        INF = float("inf")

        #store to avoid resorted lists more than once per matching
        E_nodes = sorted(self.edge_nodes, key=lambda x : x.unique_id)
        random.shuffle(E_nodes) #shuffle based on random seed to remove bias

        sorted_Rs : dict[PathEdge, list[str]] = {}

        def BFS():
            to_visit : list[PathEdge] = []
            distance : dict[PathEdge, float] = {}

            #queue unmatched nodes to visit
            for E in E_nodes:
                if E not in E_match:
                    distance[E] = 0
                    to_visit.append(E)
                else:
                    distance[E] = INF #use INF as marker for unvisited matched nodes

            shortest = INF

            while len(to_visit) > 0:
                E = to_visit.pop(0) #from front

                #skip distances longer than our shortest
                if distance[E] >= shortest:
                    continue

                #sort by string
                #indexed to avoid resorts in same matching
                #Rs_of_E = sorted_Rs.setdefault(E, sorted(self.edge_nodes[E], key=lambda x: x))
                #seeded shuffle to eliminate sorted bias for matching
                #DONT use setdefault because that will always sort the element
                if E not in sorted_Rs:
                    sorted_Rs_of_E = sorted(self.edge_nodes[E])
                    random.shuffle(sorted_Rs_of_E)
                    sorted_Rs[E] = sorted_Rs_of_E
                
                Rs_of_E = sorted_Rs[E]

                for R in Rs_of_E:
                    matched_E = R_match.get(R) #get the E assigned to R (if any)

                    #R is unassigned
                    #if this occurs for all Rs of all unmatched Es
                    #then shortest is never reassigned and stays INF
                    if matched_E is None:
                        shortest = distance[E] + 1 #current cumulative distance record for unmatched Es

                    #Marker that E was matched but not visited in the current BFS
                    elif distance[matched_E] == INF:
                        distance[matched_E] = distance[E] + 1
                        to_visit.append(matched_E)

            #return distances and the shortest distance found
            return distance, shortest

        # DFS: Find augmenting paths using BFS distances
        def DFS(E : PathEdge, distance : dict[PathEdge, float], shortest: float):

            #Rs_of_E = sorted_Rs.setdefault(E, sorted(self.edge_nodes[E], key=lambda x: x))

            #same as BFS, shuffle and avoid sorting if it already exists
            if E not in sorted_Rs:
                sorted_Rs_of_E = sorted(self.edge_nodes[E])
                random.shuffle(sorted_Rs_of_E)
                sorted_Rs[E] = sorted_Rs_of_E
            
            Rs_of_E = sorted_Rs[E]

            for R in Rs_of_E:
                matched_E = R_match.get(R)

                #assign R to E if R is unassigned
                if matched_E is None:
                    if distance[E] + 1 == shortest:
                        E_match[E] = R
                        R_match[R] = E
                        return True

                #R is assigned, check if we can reassign its E
                #to a deeper layer
                #We can only do this if the distance of the matched E is 
                #one more than the shortest distance of our current E
                elif distance.get(matched_E, INF) == distance[E] + 1:
                    if DFS(matched_E, distance, shortest):

                        #successfully reassigned R's original match 
                        #now assign R to E
                        
                        E_match[E] = R
                        R_match[R] = E
                        return True

            #failed to 
            distance[E] = INF

            return False

        # Hopcroft-Karp main loop
        while True:

            #create an alternating BFS and find
            #store shortest distance for each matched E from an unmatched E
            #and record the shortest of all of them
            distance, shortest = BFS()

            #BFS never found an augmented path
            #we've reached a perfect matching or cannot make one
            if shortest == INF:
                break

            for E in E_nodes:
                if E not in E_match:
                    DFS(E, distance, shortest)

        # Check whether every edge node was matched
        if len(E_match) != len(self.edge_nodes):
            self.matching = {}

            return False

        self.matching = E_match

        if (debug):
            log.debug("Final Matching %s:", self.id)

            for E, R in self.matching.items():
                log.debug("%s to %s", E, R)
        

        return True


class EdgeTraversal():
    def __init__(self, edges: list[Edge], traversal_type: TraversalType = TraversalType.ANY):
        self.edges = edges
        self.traversal_type = traversal_type

        #initialize bipartite graphs for use later during impossible-booking exclusion and path selection
        self.bipartiteTW = BipartiteGraph("TW")
        self.bipartitePT = BipartiteGraph("PT")
        self.bipartiteNPT = BipartiteGraph("NPT")

        #record updated edges set in traversal
        #and update it before accessing
        self.to_update : set[PathEdge] = set()

        #raise NotImplementedError(f"EdgeTraversal does not implement update before access!")

    def get_matching(self, traversal_type: TraversalType):
        if (traversal_type == TraversalType.ANY):
            return self.bipartiteTW.matching
        elif (traversal_type == TraversalType.PIZZATIME):        
            return self.bipartitePT.matching
        elif (traversal_type == TraversalType.NOTPIZZATIME):
            return self.bipartiteNPT.matching
        else:
            raise NotImplementedError(f"EdgeTraversal get_matching not implemented for {traversal_type}")
        

    def __iter__(self):
        for e in self.edges:
            yield e

    def has_no_zero_edges(self):
        for edge in self.edges:
            if (type(edge) == TransitionEdge):
                continue

            if (type(edge) == PathEdge):
                if edge.has_zero(self.traversal_type):
                    return False

        return True
    
    def __len__(self):
        return len(self.edges)

    def __contains__(self, item):
        return item in self.edges

    def contains(self, node: DoorNode | CombinedDoorNode):
        for edge in self.edges:
            if (edge.start_node == node or edge.end_node == node):
                return True

        return False

    def contains_subset(self, subset):
        if (len(self) <= len(subset)):
            return False

        for edge in subset.edges:
            if edge not in self.edges:
                return False

        return True
    

    def __str__(self):
        msg = ""

        for edge in self.edges:

            if (type(edge) == TransitionEdge):
                continue

            msg = msg + str(edge) + " > "

        return msg


