import os

class CustomError(Exception):
    def __init__(self, message):
        super().__init__(message)

class Direction:
    def __init__(self, directionName:str) -> None:
        """
        Basic container for holding direction information.

        Argumemts:
            directionName (str): Must be up, down, left, or right.

        Properties:
            name (str): Name identifer for the direction, same as directionName input except lowercase.
            alter (list[int, int]): Two element list containing a vector for the direction with values 1 and -1.
        """
        self.InvalidName = CustomError("directionName argument must 'up', 'down', 'right', or 'left'.")

        directionName = directionName.lower()
        match directionName:
            case "up":
                self.alter = [0, -1]
            case "down":
                self.alter = [0, 1]
            case "right":
                self.alter = [1, 0]
            case "left":
                self.alter = [-1, 0]
            case _:
                raise self.InvalidName
        self.name = directionName

class Tile:
    def __init__(self, lines:list[str]) -> None:
        """
        Class for making a tile using text characters.

        Arguments:
            lines (list[str]): Takes in a list of strings containing each line of the tile, going up to down.

        Properties:
            characterMap (dict): Holds all the charactes of the tile, keys are in the form "x y" for cordinates.
            baseMap (dict): characterMap at initation. Should not be changed.
            idNum (int): Unique identifer for the tile for game interaction. Should not be changed unless in creation of Map object. Set to -2 by default.
            tileDimensions (list[int]): 2 element list that contains the width and height of the tile.
        
        Methods:
            reset
            open
            testPrint
        """

        #Making sure all lines are the same length
        self.tileDimensions = [len(lines[0]), len(lines)]
        for line in lines:
            if len(line) != self.tileDimensions[0]:
                raise CustomError(f"All lines must be the same length. Raised at index {lines.index(line)}.")
        
        self.idNum = -2 #idNum for unmapped tiles

        #Making characterMap
        self.characterMap = {} #Keys are cordinates (y starts at top instead of down), values are characters
        y = 1
        while y <= len(lines):
            line = lines[y - 1]
            x = 1
            while x <= len(line):
                char = line[x - 1]
                self.characterMap[f"{x} {y}"] = char
                x += 1
            y += 1
        self.baseMap = self.characterMap

    def reset(self) -> None:
        """""Resets characterMap to what it was at construction."""
        self.characterMap = self.baseMap

    def open(self, direction:Direction) -> None:
        """
        Replaces edges of tile with a space, useful for making doors and other things of the like.

        Arguments:
            direction (Direction): Direction object to represent the side of the tile being affected.
        """
        
        match direction.name:
            case "up":
                xList = range(1, 11)
                yList = [1]
            case "down":
                xList = range(1, 11)
                yList = [5]
            case "right":
                xList = [10]
                yList = range(1, 6)
            case "left":
                xList = [1]
                yList = range(1, 6)

        for x in xList:
            for y in yList:
                self.characterMap[f"{x} {y}"] = " "

    def print(self) -> None:
        """Prints tile characters to terminal."""
        for y in range(1, self.tileDimensions[1] + 1):
            dump = ""
            for x in range(1, self.tileDimensions[0] + 1):
                dump += self.characterMap[f"{x} {y}"]
            print(dump)

    def __str__(self) -> str:
        self.print()
        return ""

def createBlankTile(tileDimenstions:list[int]) -> Tile:
    """
    Creates a Tile object where every character is " ".

    Arguments:
        tileDimensions: 2 element list containing the width and height of the tile.
    """
    
    lines = []
    for y in range(1, tileDimenstions[1] + 1):
        dump = ""
        for x in range(1, tileDimenstions[0] + 1):
            dump += " "
        lines.append(dump)

    return Tile(lines)

def overlay(front: Tile, back: Tile) -> Tile:
    """
    Overlays 2 tiles and returns the resulting Tile object.

    Arguments:
        front (Tile): The tile that takes priority. Every character in this tile will stay intact.
        back (Tile): The tile that will overlayed over. If there is a character in the front and back tile in the same place, the character in back will be deleted.
    """
    
    if front.tileDimensions != back.tileDimensions:
        raise CustomError("Front and back tile must be same size.")
    
    lines = []
    for y in range(1, front.tileDimensions[1] + 1):
        dump = ""
        for x in range(1, front.tileDimensions[0] + 1):
            frontChar = front.characterMap[f"{x} {y}"]
            backChar = back.characterMap[f"{x} {y}"]

            if frontChar == " ":
                dump += backChar
            else:
                dump += frontChar
        lines.append(dump)
    
    return Tile(lines)

class Map:
    def __init__(self, mapDimensions:list[int, int], specialTiles:dict[Tile, int], defaultTile:Tile = createBlankTile([10, 5]), emptyTiles:list[str] = []) -> None:        
        """
        Class for making a collection of Tile objects.

        Arguments:
            mapDimensions (list): A two-element list, with the first element being the maximum width of the map and the second element being the maximum height.
            specialTiles (dict): A dictonary that holds all the tiles that you want to have be not the default tile. The keys are string cordinates, and the value is a list with the first element being the Tile object, and the second being the ID you want to asign that tile.
            defaultTile (Tile): The tile the map will set if no other instructions are given. Tiles set to default will have an ID of 0. Set to be blank tile that is 10 by 5 at default.
            emptyTiles (list): A list that contains cordinates of tiles that do not need to be rendered. Tiles in this list will be given the ID of -1. Empty by default.

        Properties:
            map (dict): Dictonary that holds all the tiles. Keys are string cordinates, values are Tile objects.
            mapDimensions (list): Width and height of the map. Same as the argument of the same name.
            tileDimensions (list): Width and height of tiles in the map.
        """

        self.tileDimensions = defaultTile.tileDimensions #Note the tileDimensions is set by whatever defaultTile is set to 
        self.mapDimensions = mapDimensions
        self.map = {}

        for x in range(1, mapDimensions[0] + 1):
            for y in range(1, mapDimensions[1] + 1):
                cordinates = f"{x} {y}"

                if cordinates in specialTiles.keys() and cordinates in emptyTiles:
                    raise CustomError(f"Tile at ({x},{y}) is in both specialTiles and emptyTiles.")
                
                if cordinates in specialTiles.keys():
                    self.map[cordinates] = specialTiles[cordinates][0]
                    self.map[cordinates].idNum = specialTiles[cordinates][1]
                    if self.map[cordinates].idNum in [-2, -1, 0]:
                        raise CustomError(f"Tile at ({x}, {y}) has an ID of {self.map[cordinates].idNum}, which is reserved.")

                
                elif cordinates in emptyTiles:
                    self.map[cordinates] = createBlankTile(defaultTile.tileDimensions)
                    self.map[cordinates].idNum = -1

                else:
                    self.map[cordinates] = defaultTile
                    self.map[cordinates].idNum = 0

        #Checking to make sure all tiles have the same size
        for cords in self.map:
            currentDimensions = self.map[cords].tileDimensions
            if self.tileDimensions != currentDimensions:
                raise CustomError(f"All tiles in the map must have the same dimensions. Error was raised at {cords}.")

    def print(self, center:list[int], radius:int, centerTile:Tile = None, clear:bool = True) -> None:
        """
        Prints a Map object to the terminal centered on a tile.

        Arguments:
            center (list): A cordinate for where the map will be centered.
            radius (int): How far away from the center that tiles will be printed.
            centerTile (Tile): Replaces the center tile with the tile object given. Will not replace if left to None. None by default.
            clear (bool): Handles if os.system(clear) is run before printing. True by default.
        """
        if clear:
            os.system("clear")

        #All range variables are lists with 0 being min and 1 being max
        xTileRange = [center[0] - radius, center[0] + radius]
        yTileRange = [center[1] - radius, center[1] + radius]
        characterDict = {}

        #Cycles through tiles
        for tilex in range(xTileRange[0], xTileRange[1] + 1):
            for tiley in range(yTileRange[0], yTileRange[1] + 1):
                if f"{tilex} {tiley}" in self.map.keys():
                    targetTile = self.map[f"{tilex} {tiley}"]
                    
                    if [tilex, tiley] == center and centerTile != None:
                        targetTile = overlay(centerTile, self.map[f"{tilex} {tiley}"])

                    xCharRange = [tilex * self.tileDimensions[0] - (self.tileDimensions[0] - 1), tilex * self.tileDimensions[0]]
                    yCharRange = [tiley * self.tileDimensions[1] - (self.tileDimensions[1] - 1), tiley * self.tileDimensions[1]]

                    #Cycles through characters in tile
                    for charx in range(xCharRange[0], xCharRange[1] + 1):
                        for chary in range(yCharRange[0], yCharRange[1] + 1):
                            characterDict[f"{charx} {chary}"] = targetTile.characterMap[f"{charx % self.tileDimensions[0] if charx % self.tileDimensions[0] != 0 else self.tileDimensions[0]} {chary % self.tileDimensions[1] if chary % self.tileDimensions[1] != 0 else self.tileDimensions[1]}"]

        xTotalRange = [(xTileRange[0] - 1) * self.tileDimensions[0] + 1, (xTileRange[1] + 1 - xTileRange[0]) * self.tileDimensions[0]]
        yTotalRange = [(xTileRange[0] - 1) * self.tileDimensions[1] + 1, (yTileRange[1] + 1 - yTileRange[0]) * self.tileDimensions[1]]

        for chary in range(yTotalRange[0], yTotalRange[1] + 1):
            dump = ""
            for charx in range(xTotalRange[0], xTotalRange[1] + 1):
                try:
                    dump += characterDict[f"{charx} {chary}"]
                except KeyError:
                    dump += " "
            print(dump)

    def checkIfClear(self, targetPos:list[int], clearIDs:list[int] = [0]) -> bool:
        """
        Does a basic check to see if a tile is 'clear' from cordinates. Retruns a bool that is True if the tile is clear and False if not. Useful for player movement to see if they can go on a tile. 

        Arguments:
            targetPos (list[int]): The position you are checking.
            clearIDs (list[int]): A list containing all the tile IDs that the function will return with true. Only contains 0 (the ID for default tiles) by default.
        """
        
        try:
            targetTile = self.map[f"{targetPos[0]} {targetPos[1]}"]
        except KeyError:
            return False
        
        if targetTile.idNum in clearIDs:
            return True
        else:
            return False


