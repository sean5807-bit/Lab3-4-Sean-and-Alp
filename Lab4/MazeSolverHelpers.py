"""
CS 1301 Robotics Track
Maze Solver - Autograded Functions
"""
# DO NOT MODIFY THESE LINES OF CODE
##################################################################################
from collections import deque
import math as m # Math module is imported for your use
##################################################################################
# Helper Functions
class Cell:
    # Represents a single cell in the maze's grid
    def __init__(self, x, y, neighbor = None, visited = False, cost = 0, flooded = False):
        self.coords = (x, y)
        self.neighbors = []
        self.visited = visited
        self.cost = cost
        self.flooded = flooded
        # Initializes a cell with its coordinates and default attributes
        pass

class Maze:
    # Manages the grid of Cells and handles maze-wide algorithms
    def __init__(self, nXCells, nYCells):
        cdict = {}
        for x in range(nXCells):
            for y in range(nYCells):
                cdict[(x,y)] = Cell(x, y)
        self.grid = cdict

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
