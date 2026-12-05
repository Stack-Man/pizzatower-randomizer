PT Room Randomizer generation logic.

Load seeds using https://github.com/Stack-Man/pizzatower-randomizer-loader

Generate a randomizer seed. V 1.0 Created By Stack Man.

You need python 3.1 or later to run if you don't use the onefile exe version


1. windows search for command prompt
2. Copy the directory of the main.py/RandomizerGenerator.exe, for example, `C:\Users\username\Desktop\pizzatower-randomizer`
3. use the command `cd` followed by the path, `C:\Users\username\Desktop\pizzatower-randomizer`
4. run the command `python main.py [flags]` or for exe, `.\RandomizerGenerator.exe [flags]` 

example `python main.py -t P -s 22`

options:
  -h, --help            show this help message and exit
  
  -s, --seed SEED       Randomization Seed. Blank is random seed.
  
  -t, --traverse_mode TRAVERSE_MODE
  
                        How rooms connect to each other.
                        
                              P, PERFECT: Exact match only. (Least successful).
                              
                              D, DIRECTIONAL: Directions must match.
                              
                              DD, DIRECTIONAL_OR_DOORS: Directions must match or be a door.
                              
                              NT, NO_TURNAROUNDS: Directions cannot flip you around. (Default)
                              
                              NR, NO_RESTRICTIONS: No restrictions. (Most successful).
                              
  -g, --growth_mode GROWTH_MODE
  
                        How level growth is priotizied.
                        
                              EG, EQUAL_GROWTH: Every level/segment is grown once before repeating.
                              
                              EL, EQUAL_LENGTH: Shortest level/segment is grown first. (Default)
                              
  -v, --verbose         Enable verbose output


TODO:

1. option to treat some E/J as EB/JB
2. key loop logic
3. self loop logic
4. exclude loop doors flag
5. GEN: trickytreat_? the tall one tries to go down past a oneway (its a branch room)
6. GEN: badland_? tries to go backwards past a tnt with no firemouth (also an optional branch)
7. GEN: pizzascape also tries to treat 
