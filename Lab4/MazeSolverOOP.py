"""
CS 1301 Robotics Track - Lab 4
Maze Solver
Spring - 2026
"""


"""
Bonus CODE meaning:
orange = wall ahead
yellow/blue/cyan/white = left/straight/right/back
purple = dead end
red = crashed
green = made it
"""

# DO NOT MODIFY THESE LINES OF CODE
##################################################################################
from irobot_edu_sdk.backend.bluetooth import Bluetooth
from irobot_edu_sdk.robots import event, hand_over, Color, Robot, Root, Create3
from irobot_edu_sdk.music import Note
from collections import deque

import math as m # Math module is imported for your use
##################################################################################

# robot is the instance of the robot that will allow us to call its methods.
robot = Create3(Bluetooth("YUCHAN-BOT"))

"""
Helpful Reminders:
Refer to the following Canvas pages for initial help with this assignment:
    - IR Sensors
    - Global Variables
    - Asynchronus Functions
    - Robot Navigation
    - Boolean Flag Variables (I, II, & III)

Work on the Autograded functions in LabX_Aux.py and check them before implementing
them here.

Stop by Office Hours or make a post on Ed Discussion for additional help!
(Refer to the Ed Discussion Guidelines)

My Notes:
"""

# === FLAG VARIABLES
HAS_COLLIDED = False
HAS_ARRIVED = False

# === MAZE CONSTANTS
N_X_CELLS = 3
N_Y_CELLS = 3
CELL_DIM = 50

# === ROBOT STATE VARIABLES
PREV_CELL = None
START = (2,0)
CURR_CELL = START
DESTINATION = (0,0)

# === PROXIMITY TOLERANCES
WALL_THRESHOLD = 80

# ==========================================================
# Object-Oriented Maze Representation

class Cell:
    # Represents a single cell in the maze's grid
    def __init__(self, x, y, neighbor = None, visited = False, cost = 0, flooded = False):
        self.coords = (x, y)
        self.neighbors = []
        self.visited = visited
        self.cost = cost
        self.flooded = flooded
        # Initializes a cell with its coordinates and default attributes
        

class Maze:
    # Manages the grid of Cells and handles maze-wide algorithms
    def __init__(self, nXCells, nYCells):
        cdict = {}
        for x in range(nXCells):
            for y in range(nYCells):
                cdict[(x,y)] = Cell(x, y)
        self.grid = cdict
        self.add_all_neighbors(nXCells, nYCells)

    def get_cell(self, coords):
        try:
            return(self.grid[coords])
        except:
            return None

    def add_all_neighbors(self, nXCells, nYCells):
        for x in range(nXCells):
            for y in range(nYCells):
                nlist = [(x-1, y), (x, y-1), (x, y+1), (x+1, y)]
                for ntup in nlist:
                    (tx, ty) = ntup
                    if tx < 0 or tx >= nXCells or ty < 0 or ty >= nYCells:
                        continue
                    self.grid[(x,y)].neighbors.append(ntup)

    def update_neighbors(self, current_coords, navigable_neighbors):
        self.get_cell(current_coords).neighbors = navigable_neighbors
        for coords, cell in self.grid.items():
            if coords == current_coords:
                continue
            if coords in navigable_neighbors:
                if current_coords not in cell.neighbors:
                    cell.neighbors.append(current_coords)
            elif current_coords in cell.neighbors:
                cell.neighbors.remove(current_coords)
        

    def update_costs(self, goal_coords):
        # Runs the flood-fill algorithm to update the cost for every cell
        for cell in self.grid.values():
            cell.flooded = False

        goal_cell = self.get_cell(goal_coords)
        if not goal_cell: return

        queue = deque([goal_cell])
        goal_cell.cost = 0
        goal_cell.flooded = True

        while queue:
            current = queue.popleft()
            for neighbor_coords in current.neighbors:
                neighbor_cell = self.get_cell(neighbor_coords)
                if neighbor_cell and not neighbor_cell.flooded:
                    neighbor_cell.flooded = True
                    neighbor_cell.cost = current.cost + 1
                    queue.append(neighbor_cell)

    def get_next_cell(self, current_coords):
        undict = []
        vdict = []
        #not actually dicts, had to convert to tuple lists because of errors
        for ntup in self.get_cell(current_coords).neighbors:
            cell = self.get_cell(ntup)
            if cell.visited:
                vdict.append((cell.cost, ntup))
            else:
                undict.append((cell.cost, ntup))
        if undict:
            return min(undict)[1]
        elif vdict:
            return min(vdict)[1]
        else:
            return None

# ==========================================================
# FAIL SAFE MECHANISMS

@event(robot.when_touched, [True, True])
async def when_either_button_touched(robot):
    global HAS_COLLIDED
    HAS_COLLIDED = True
    await robot.set_wheel_speeds(0, 0)
    await robot.set_lights_rgb(255, 0, 0)
    # BONUS: the beep shows that fail safe happened
    await robot.play_note(Note.C4, 0.3)

@event(robot.when_bumped, [True, True])
async def when_either_bumped(robot):
    global HAS_COLLIDED
    HAS_COLLIDED = True
    await robot.set_wheel_speeds(0, 0)
    await robot.set_lights_rgb(255, 0, 0)
    # BONUS: the beep shows that fail safe happened
    await robot.play_note(Note.C4, 0.3)

# ==========================================================
# Helper Functions

def getRobotOrientation(heading):
    if heading > 315:
        return "E"
    if heading >225:
        return "S"
    if heading > 135:
        return "W"
    if heading > 45:
        return "N"
    return "E"

def getPotentialNeighbors(currCell, orient):
    x, y = currCell
    alist = [(x-1,y), (x, y+1), (x+1,y), (x, y-1)]
    ddict = {"N": 0, "E": 1, "S": 2, "W": 3}
    rlist = alist[ddict[orient]:] + alist[:ddict[orient]]
    return rlist

def getWallConfiguration(IR0, IR3, IR6, threshold):
    blist = []
    if round(4095/IR0, 3) < threshold:
        blist.append(True)
    else:
        blist.append(False)
    if round(4095/IR3, 3) < threshold:
        blist.append(True)
    else:
        blist.append(False)
    if round(4095/IR6, 3) < threshold:
        blist.append(True)
    else:
        blist.append(False)
    return blist

def getNavigableNeighbors(wallsAroundCell, possibleNeighbors, prevCell, nXCells, nYCells):
    rlist = []
    if prevCell != None:
        rlist.append(prevCell)
    for i in range(3):
        if wallsAroundCell[i] == False:
            (x,y) = possibleNeighbors[i]
            if x>= 0 and x < nXCells and y>=0 and y< nYCells:
                rlist.append((x,y))
    return rlist

def checkCellArrived(currentCell, dest):
    if currentCell == dest:
        return True
    else:
        return False

# ==========================================================
# INITIALIZE MAZE OBJECT

# Create an instance of the Maze class
maze = Maze(N_X_CELLS, N_Y_CELLS)

# Mark the starting cell as visited within the maze object
maze.get_cell(CURR_CELL).visited = True

# ==========================================================
# EXPLORATION AND NAVIGATION

async def navigateToNextCell(robot, nextCell, orient):
    global maze, PREV_CELL, CURR_CELL, CELL_DIM
    global HAS_COLLIDED

    #want to figure out what cell to go to next
    directions = getPotentialNeighbors(CURR_CELL, orient)
    turn = directions.index(nextCell)

    if HAS_COLLIDED:
        return

    #BONUS CODE. the light color shoows which way the robot is going.
    #if color doesn't match turn then something is up
    if turn == 0:
        await robot.set_lights_rgb(255, 255, 0)    # yellow = left
    elif turn == 1:
        await robot.set_lights_rgb(0, 0, 255)      # blue = straight
    elif turn == 2:
        await robot.set_lights_rgb(0, 255, 255)    # cyan = right
    elif turn == 3:
        await robot.set_lights_rgb(255, 255, 255)  # white = turn around


    #turn to face the next cell you want
    if turn == 0:
        await robot.turn_left(90)
    elif turn == 2:
        await robot.turn_right(90)
    elif turn == 3:
        await robot.turn_left(180)
    # turn == 1 means it's already in front, so no need to trun at all

    if HAS_COLLIDED:
        return


    #this moves the robot one cell forward
    await robot.set_lights_rgb(0, 0, 255)
    await robot.move(CELL_DIM)


    # Update the robot's position in the maze
    PREV_CELL = CURR_CELL
    CURR_CELL = nextCell
    maze.get_cell(CURR_CELL).visited = True


@event(robot.when_play)
async def navigateMaze(robot):
    global HAS_COLLIDED, HAS_ARRIVED
    global PREV_CELL, CURR_CELL, START, DESTINATION
    global maze, N_X_CELLS, N_Y_CELLS, CELL_DIM, WALL_THRESHOLD
    # DO NOT MODIFY THESE LINES OF CODE
    # DO NOT PUT ANY CODE BEFORE THIS SECTION
    ##################################################################################
    # Check the battery level and return a warning message
    battery = await robot.get_battery_level()
    print('Battery:', battery[0], 'mV; ', battery[1], '%')
    if battery[1] <= 30:
        print("Low battery. Charge the robot, otherwise it may not behave as intended.")
    ##################################################################################
    
    # The main loop will now call methods on the 'maze' object
    
    await robot.set_lights_rgb(0, 0, 255)  # blue = exploring

    while not HAS_COLLIDED and not HAS_ARRIVED:
        #this reads the sensors and figure out which way the robot is facing
        ir = (await robot.get_ir_proximity()).sensors
        pos = await robot.get_position()
        orient = getRobotOrientation(pos.heading)



        #this finds which neighboring cells are open
        walls = getWallConfiguration(ir[0], ir[3], ir[6], WALL_THRESHOLD)
        potential = getPotentialNeighbors(CURR_CELL, orient)
        navigable = getNavigableNeighbors(walls, potential, PREV_CELL, N_X_CELLS, N_Y_CELLS)
        

        # Bonus blink orange and beep when there's a wall in front,
        # so you can check the IR sensors and WALL_THRESHOLD are detecting walls
        if walls[1]:
            await robot.set_lights_blink_rgb(255, 128, 0)
            await robot.play_note(Note.A4, 0.2)
            await robot.wait(0.5)

    #updates the map and chooses next cell
        maze.update_neighbors(CURR_CELL, navigable)
        maze.update_costs(DESTINATION)
        next_cell = maze.get_next_cell(CURR_CELL)

         #stop robot if nowhere to go
        if next_cell is None:
            # BONUS: blinking purple + low beep means a dead end dead end
            # (different from red so you can tell it apart from a crash)
            await robot.set_lights_blink_rgb(128, 0, 255)
            await robot.play_note(Note.C4, 0.5)
            break

        #moves to the next cell
        await navigateToNextCell(robot, next_cell, orient)

        #check if we made it to the destination 
        if checkCellArrived(CURR_CELL, DESTINATION):
                HAS_ARRIVED = True

        await robot.set_wheel_speeds(0, 0)
        if HAS_ARRIVED:
            await robot.set_lights_spin_rgb(0, 255, 0)  # spinning green = success   BONUS code
            await robot.play_note(Note.A5, 0.75)
        elif HAS_COLLIDED:
            await robot.set_lights_rgb(255, 0, 0)  # solid red = crashed

robot.play()