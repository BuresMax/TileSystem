import os

def normalizeDirection(user:str) -> str:
    """Normalize a user-provided direction string to a canonical value.

    Accepts full direction names and WASD single-letter inputs (case-insensitive)
    and returns one of: "up", "right", "down", "left". If the input is
    not recognized, the function returns ``None``.

    Args:
        user (str): Direction input provided by the user (e.g. "Up", "w",
            "LEFT", "d").

    Returns:
        Optional[str]: Canonicalized direction string ("up", "right",
            "down", "left") or ``None`` if the input is invalid.
    """
    user = user.lower()
    match user:
        case "up"| "w":
            return "up"
        case "right" | "d":
            return "right"
        case "down" | "s":
            return "down"
        case "left" | "a":
            return "left"
        case _:
            return None

def directionAlter(direction:str) -> list[int]:
    """Convert a canonical direction string to a 2D integer vector.

    The function accepts one of the canonical direction strings produced by
    `normalizeDirection` ("up", "right", "down", "left") and returns a
    two-element list representing the x and y offset for that direction. The
    coordinate convention used is: positive x is to the right, positive y is
    downwards.

    Args:
        direction (str): Canonical direction name ("up", "right", "down",
            "left").

    Returns:
        Optional[list[int]]: Two-element list [dx, dy] representing the offset
            for the given direction, or ``None`` if the input is not
            recognized.
    """
    match direction:
        case "up":
            return [0, -1]
        case "right":
            return [1, 0]
        case "down":
            return [0, 1]
        case "left":
            return [-1, 0]

def vectorToCords(vector:list[int]) -> str:
    """Convert a 2-element integer vector [x, y] to a coordinate string "x y"."""
    return f"{vector[0]} {vector[1]}"

def cordsToVector(cords:str) -> list[int]:
    """Convert a coordinate string "x y" into a two-element integer list [x, y]."""
    cords = cords.split()
    dump = []
    for num in cords:
        dump.append(int(num))
    return dump

def getDictDimensions(data:dict) -> list[int]:
    """Compute the width and height of a map stored as a coordinate-keyed dict.

    The `data` dictionary is expected to use string keys with two integer
    coordinates separated by whitespace (e.g. "3 5"). This function finds the
    maximum x and y coordinates present in the keys and returns them as a two
    element list: ``[width, height]``.

    Args:
        data (dict): Mapping where keys are coordinate strings like
            "x y" and values are the map contents at that coordinate.

    Returns:
        list[int]: Two-element list where the first element is the maximum x
            coordinate (width) and the second element is the maximum y
            coordinate (height). If `data` is empty, returns ``[0, 0]``.
    """
    width = 0
    height = 0
    for cord in data.keys():
        cord = cordsToVector(cord)
        if cord[0] > width:
            width = cord[0]
        if cord[1] > height:
            height = cord[1]
    
    return [width, height]

class PrintMap:
    """Manage and render a 2D tile map backed by a coordinate-keyed dict.

    The `PrintMap` class provides a lightweight representation of a 2D grid
    where each cell is stored in a dictionary keyed by a coordinate string
    of the form "x y" (1-indexed). The constructor accepts either a 2D list
    (rows of equal length) or an existing coordinate->value dict. Internally
    the map is normalized so that coordinates start at 1 when practical.

    Attributes:
        map (dict): Mapping from coordinate strings ("x y") to cell values
            (typically single-character strings).
        width (int): Maximum x coordinate present in `map` (map width).
        height (int): Maximum y coordinate present in `map` (map height).

    Methods:
        normalize(): Shift coordinates so the minimum x and y start at 1.
        add(direction, amount, character): Add rows/columns at the given
            side of the map populated with `character`.
        remove(direction, amount): Remove rows/columns from the given side
            of the map.
        line(startPoint, endPoint, character): Draw a straight horizontal or
            vertical line between two points (inclusive).
        box(topLeftCorner, bottomRightCorner, fill, character): Draw a box
            (outline or filled) using `character`.
        print(): Print a visual representation of the map to stdout.
    """
    
    def __init__(self, mapData) -> None:
        """Initialize a PrintMap from a 2D list or a coordinate-keyed dict.

        Args:
            mapData (list | dict): Either a 2D list of rows (each row must be
                the same length) or a dict mapping coordinate strings
                "x y" to cell values.

        Raises:
            Exception: If the input list rows are not of equal length or if
                `mapData` is an unsupported type.
        """
        if type(mapData) == list:
            #Error testing
            for line in mapData:
                if len(mapData[0]) != len(line):
                    raise Exception("All entries in the list must be same length.")

            self.map = {}
            for x in range(0, len(mapData[0])):
                for y in range(0, len(mapData)):
                    self.map[f"{x + 1} {y + 1}"] = mapData[y][x]

        elif type(mapData) == dict:
            self.map = mapData

        else:
            raise Exception(f"{type(mapData)} not supported data type for mapData.")
        
        dimensions = getDictDimensions(self.map)
        self.width = dimensions[0]
        self.height = dimensions[1]

    def normalize(self) -> None:
        """Shift map coordinates so the minimum x and y start at 1.

        Scans all keys in `self.map` to determine the minimum x and y values.
        If either minimum is greater than 1, shifts every coordinate so the
        map's top-left corner becomes (1, 1). This modifies `self.map` in
        place.
        """
        xmin = None
        ymin = None

        for coordinates in self.map.keys():
            intCords = cordsToVector(coordinates)

            #Just runs first loop
            if xmin == None and ymin == None:
                xmin = intCords[0]
                ymin = intCords[1]
                continue

            if intCords[0] < xmin:
                xmin = intCords[0]
            if intCords[1] < ymin:
                ymin = intCords[1]

        if xmin == 1 and ymin == 1: #Already clean!
            return None
            
        #Getting numbers to alter new map by
        alter = [1 - xmin, 1 - ymin]

        dump = {}
        for cord in self.map.keys():
            intCords = cordsToVector(cord)
            dump[vectorToCords([intCords[0] + alter[0], intCords[1] + alter[1]])] = self.map[cord]
        self.map = dump

    def add(self, direction:str, amount:int, character:str) -> None:
        """Add rows or columns of `character` to one side of the map.

        The `direction` may be a canonical direction ("up", "right", "down",
        "left") or a WASD single-letter input; it is normalized internally.
        `amount` controls how many rows/columns are added; `character` is the
        value used to populate the new cells. The map is normalized and the
        stored `width`/`height` are updated after the operation.

        Args:
            direction (str): Side to add to ("up", "down", "left", "right"
                or corresponding single-letter inputs).
            amount (int): Number of rows/columns to add.
            character (str): Value to fill new cells with.

        Raises:
            Exception: If `direction` is not recognized.
        """
        direction = normalizeDirection(direction)
        if direction == None:
            raise Exception("Invalid direction input.")

        match direction: #Setting alter and base
            case "up" | "left":
                alter = -1
                base = 1
            case "down":
                alter = 1
                base = self.height
            case "right":
                alter = 1
                base = self.width
      
        if direction == "down" or direction == "up":
            for x in range(1, self.width + 1):
                for y in range(1, amount + 1):
                    self.map[f"{x} {base + y * alter}"] = character

        else:
            for y in range(1, self.height + 1):
                for x in range(1, amount + 1):
                    self.map[f"{base + x * alter} {y}"] = character

        self.normalize()

        dimensions = getDictDimensions(self.map)
        self.width = dimensions[0]
        self.height = dimensions[1]

    def remove(self, direction:str, amount:int) -> None:
        """Remove rows or columns from one side of the map.

        `direction` accepts the same inputs as `add`. `amount` controls how many
        rows/columns are removed. After removal the map is normalized and the
        stored `width`/`height` are updated.

        Args:
            direction (str): Side to remove from ("up", "down", "left",
                "right" or single-letter alias).
            amount (int): Number of rows/columns to remove.

        Raises:
            Exception: If `direction` is not recognized.
        """
        direction = normalizeDirection(direction)
        if direction == None:
            raise Exception("Invalid direction input.")

        match direction: #Setting alter and base
            case "up" | "left":
                alter = 1
                base = 1
            case "down":
                alter = -1
                base = self.height
            case "right":
                alter = -1
                base = self.width  

        if direction == "down" or direction == "up":
            for x in range(1, self.width + 1):
                for y in range(0, amount):
                    self.map.pop(vectorToCords([x, base + y * alter]))
        
        else:
            for y in range(1, self.height + 1):
                for x in range(0, amount):
                    self.map.pop(vectorToCords([base + x * alter, y]))

        self.normalize()

        dimensions = getDictDimensions(self.map)
        self.width = dimensions[0]
        self.height = dimensions[1]

    def line(self, startPoint:list[int], endPoint:list[int], character:str) -> None:
        """Draw a straight horizontal or vertical line between two points.

        Both `startPoint` and `endPoint` are inclusive and represented as
        two-element lists [x, y]. Only strictly horizontal or vertical lines
        are supported; attempting to draw a diagonal line raises an
        Exception.

        Args:
            startPoint (list[int]): [x, y] start coordinate (inclusive).
            endPoint (list[int]): [x, y] end coordinate (inclusive).
            character (str): Value to fill the line cells with.

        Raises:
            Exception: If the provided points do not form a straight line.
        """
        if startPoint[0] == endPoint[0]:
            for y in range(startPoint[1], endPoint[1] + 1):
                self.map[vectorToCords([startPoint[0], y])] = character
        elif startPoint[1] == endPoint[1]:
            for x in range(startPoint[0], endPoint[0] + 1):
                self.map[vectorToCords(x, startPoint[1])] = character
        else:
            raise Exception("Must be straight line.")
        
    def box(self, topLeftCorner:list[int], bottomRightCorner:list[int], fill:bool, character:str) -> None:
        """Draw a rectangular box defined by two corner coordinates.

        The rectangle spans from `topLeftCorner` to `bottomRightCorner` (both
        inclusive). If `fill` is True the rectangle is filled; otherwise only
        the border is drawn. Cells are populated with `character`.

        Args:
            topLeftCorner (list[int]): [x, y] of the top-left corner.
            bottomRightCorner (list[int]): [x, y] of the bottom-right corner.
            fill (bool): If True, fill the interior; if False, draw only the
                border.
            character (str): Value to draw with.
        """
        for x in range(topLeftCorner[0], bottomRightCorner[0] + 1):
            for y in range(topLeftCorner[1], bottomRightCorner[1] + 1):
                if not(x in [topLeftCorner[0], bottomRightCorner[0]]) and not(y in [topLeftCorner[1], bottomRightCorner[1]]) and not fill:
                    continue

                self.map[vectorToCords([x, y])] = character

    def overlay(self, add:"PrintMap", addPos:list[int], fade:bool = False) -> None:
        for x in range(0, add.width):
            for y in range(0, add.height):
                if not fade or add.map[vectorToCords([x + 1, y + 1])] != " ":
                    self.map[vectorToCords([addPos[0] + x, addPos[1] + y])] = add.map[vectorToCords([x + 1, y + 1])]

    def print(self, clear:bool = True):
        """Print the map to stdout line by line from y=1..height.

        Builds each row string by concatenating cell values from x=1..width and
        prints the result. Assumes all coordinates within the bounding box are
        present in `self.map`.
        """
        if clear:
            os.system("clear")

        for y in range(1, self.height + 1):
            dump = ""
            for x in range(1, self.width + 1):
                dump += self.map[vectorToCords([x, y])]
            print(dump)

    def __str__(self):
        self.print()
        return ""

def createBlankMap(dimensions:list[int]) -> PrintMap:
    finalList = []
    for _ in range(0, dimensions[1]):
        dump = ""
        for _ in range(0, dimensions[0]):
            dump += " "
        finalList.append(dump)
    
    return PrintMap(finalList)

class Choice:
    def __init__(self, inactiveMapData, activeMapData, position:list[int], upLink = None, downLink = None, rightLink = None, leftLink = None):
        self.inactiveMap = PrintMap(inactiveMapData)
        self.activeMap = PrintMap(activeMapData)
        self.active = False
        self.position = position
        self.links = {
            "up": upLink,
            "down": downLink,
            "right": rightLink,
            "left": leftLink
        }

class Menu(PrintMap):
    def __init__(self, mapData, choices:dict[Choice], startID):
        super().__init__(mapData)
        for choice in choices:
            target = choices[choice]
            if choice == startID:
                self.overlay(target.activeMap, target.position)
            else:
                self.overlay(target.inactiveMap, target.position)
            
        self.position = startID
        self.choices = choices

    def changePosition(self, direction:str) -> None:
        direction = normalizeDirection(direction)
        
        currentChoice = self.choices[self.position]
        targetChoiceKey = currentChoice.links[direction]

        if targetChoiceKey == None:
            return None
        
        targetChoice = self.choices[targetChoiceKey]
        self.position = targetChoiceKey

        self.overlay(targetChoice.activeMap, targetChoice.position)
        self.overlay(currentChoice.inactiveMap, currentChoice.position)

class TileMap:
    def __init__(self, mapDimensions:list[int], tileDimensions:list[int], tile:PrintMap = None) -> None:
        if tile == None:
            tile = createBlankMap(tileDimensions)
        
        self.map = {}
        for x in range(1, mapDimensions[0] + 1):
            for y in range(1, mapDimensions[1] + 1):
                self.map[vectorToCords([x, y])] = tile

        self.defaultTile = tile
        self.tileDimensions = tileDimensions
        self.mapDimensions = mapDimensions

    def line(self, points:list[list[int]], tile:PrintMap) -> None:
        if tile.width != self.defaultTile.width or tile.height != self.defaultTile.height:
            raise Exception("Given tile must be the same size as the rest of the map.")
        
        vertical = False
        if points[0][0] == points[1][0]:
            vertical = True
        
        horizontal = False
        if points[0][1] == points[1][1]:
            horizontal = True

        if not horizontal and not vertical:
            raise Exception("Line must be straight.")
        
        if vertical:
            rangeBottom = min(points[0][1], points[1][1])
            rangeTop = max(points[0][1], points[1][1])
            for y in range(rangeBottom, rangeTop + 1):
                self.map[vectorToCords([points[0][0], y])] = tile

        elif horizontal:
            rangeBottom = min(points[0][0], points[1][0])
            rangeTop = max(points[0][0], points[1][0])
            for x in range(rangeBottom, rangeTop + 1):
                self.map[vectorToCords([x, points[0][1]])] = tile

    def boundry(self, wallTile:PrintMap):
        self.line([[1, 1], [self.mapDimensions[0], 1]], wallTile)
        self.line([[1, 1], [1, self.mapDimensions[1]]], wallTile)
        self.line([self.mapDimensions, [self.mapDimensions[0], 1]], wallTile)
        self.line([[1, self.mapDimensions[1]], self.mapDimensions], wallTile)

    def getPrintMap(self) -> PrintMap:
        dump = {}
        
        charDimensions = [self.mapDimensions[0] * self.tileDimensions[0], self.mapDimensions[1] * self.tileDimensions[1]]
        for x in range(1, charDimensions[0] + 1):
            for y in range(1, charDimensions[1] + 1):
                tileCords = []         
                for i in range(0, 2):
                    if [x, y][i] % self.tileDimensions[i] == 0:
                        alter = 0
                    else:
                        alter = 1
                    tileCords.append(([x, y][i] // self.tileDimensions[i]) + alter)
                targetTile = self.map[vectorToCords(tileCords)]                
                
                inTileCords = []
                for i in range(0, 2):
                    if [x, y][i] % self.tileDimensions[i] == 0:
                        inTileCords.append(self.tileDimensions[i])
                    else:
                        inTileCords.append([x,y][i] % self.tileDimensions[i])
                
                dump[vectorToCords([x, y])] = targetTile.map[vectorToCords(inTileCords)]

        return PrintMap(dump)

    def print(self, center:list[int], radius:int):
        tempMap = self.getPrintMap()
        tempMapDim = [tempMap.width, tempMap.height]
        xCharRadius = radius * self.tileDimensions[0]
        yCharRadius = radius * self.tileDimensions[1]

        centerCornerPos = [(center[0] - 1) * self.tileDimensions[0] + 1, (center[1] - 1) * self.tileDimensions[1] + 1]

        if centerCornerPos[0] - xCharRadius > 1:
            tempMap.remove("left", centerCornerPos[0] - xCharRadius - 1)

        if centerCornerPos[1] - yCharRadius > 1:
            tempMap.remove("up", centerCornerPos[1] - yCharRadius - 1)

        if centerCornerPos[0] + self.tileDimensions[0] + xCharRadius - 1 < tempMapDim[0]:
            tempMap.remove("right", centerCornerPos[0] + self.tileDimensions[0] + xCharRadius - 1)
        
        if centerCornerPos[1] + self.tileDimensions[1] + yCharRadius - 1 < tempMapDim[1]:
            tempMap.remove("down", centerCornerPos[1] + self.tileDimensions[1] + yCharRadius - 1)

        tempMap.print()
     
    def __str__(self):
        self.getPrintMap().print()
        return ""

    