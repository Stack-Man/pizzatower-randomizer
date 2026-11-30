#Author: Stack Man
#Date: 11/9/2026

#Run the program


#TODO: Self key loop for ruins_1, crust cove, pizzascape, fast food saloon

#TODO: collect data on most commonly failed path connections during generation
#to get an idea of what type of edges are most valuable and we should avoid using

#TODO: for a DB room, only the edge removing the room gets marked as updated
#other edges using that room have the DB room removed
#but they aren't marked as updated

#for now, we always update every edge that was *supposed* to have an edge removed
#even if its status was not really meant to change

#what we should do is, upon cleaning all paths of a DB room,
#we should selectively mark all of those edges containing the room
#