import os
import copy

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
        self.ID = -2
        self.type = "none"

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
        """Overlay another `PrintMap` onto this map at a specified position.

        The method copies cells from the `add` map into `self.map` starting at
        `addPos` (interpreted as an [x, y] coordinate). If `fade` is True, only
        non-space characters from the `add` map will overwrite cells in the
        base map; otherwise all characters are copied.

        Args:
            add (PrintMap): The source map to overlay onto this map.
            addPos (list[int]): Two-element [x, y] position in this map where
                the top-left of `add` will be placed. Coordinates are 1-based
                like the rest of the module.
            fade (bool): If True, treat space characters in `add` as transparent
                and do not overwrite the destination cells. Defaults to False.

        Returns:
            None: Modifies `self.map` in place.
        """
        for x in range(0, add.width):
            for y in range(0, add.height):
                if not fade or add.map[vectorToCords([x + 1, y + 1])] != " ":
                    self.map[vectorToCords([addPos[0] + x, addPos[1] + y])] = add.map[vectorToCords([x + 1, y + 1])]

    def bold(self) -> None:
        for cords in self.map.copy():
            match self.map[cords]:
                case "─":
                    char = "━"
                case "│":
                    char = "┃"
                case "┌":
                    char = "┏"
                case "┐":
                    char = "┓"
                case "└":
                    char = "┗"
                case "┘":
                    char = "┛"
                case "├":
                    char = "┣"
                case "┤":
                    char = "┫"
                case "┬":
                    char = "┳"
                case "┴":
                    char = "┻"
                case "┼":
                    char = "╋"
                case _:
                    char = self.map[cords]
            
            self.map[cords] = char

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
    """Create a blank `PrintMap` filled with space characters.

    The returned `PrintMap` will have dimensions specified by
    `dimensions` where `dimensions[0]` is the width (x) and
    `dimensions[1]` is the height (y). Each cell is initialized to a single
    space character (" ").

    Args:
        dimensions (list[int]): Two-element list [width, height] describing
            the size of the blank map in character cells.

    Returns:
        PrintMap: A new `PrintMap` instance populated with spaces.
    """
    finalList = []
    for _ in range(0, dimensions[1]):
        dump = ""
        for _ in range(0, dimensions[0]):
            dump += " "
        finalList.append(dump)
    
    return PrintMap(finalList)

class Choice:
    """Represent a selectable option consisting of inactive/active visuals.

    A `Choice` holds two `PrintMap` representations (inactive and active)
    and a position where those maps should be overlaid when rendering a
    `Menu`. Navigation links to other choices can be provided.
    """
    def __init__(self, inactiveMapData, activeMapData, position:list[int], upLink = None, downLink = None, rightLink = None, leftLink = None):
        """Initialize a `Choice`.

        Args:
            inactiveMapData (list|dict|PrintMap): Map data (2D list or
                coordinate dict) or a `PrintMap` used to render the choice when
                it is inactive.
            activeMapData (list|dict|PrintMap): Map data or `PrintMap` used
                to render the choice when it is active/selected.
            position (list[int]): Two-element [x, y] position where the
                choice's map will be overlaid within a containing `Menu`.
            upLink: Key (ID) of the choice reached by moving up from this
                choice, or None.
            downLink: Key (ID) of the choice reached by moving down from this
                choice, or None.
            rightLink: Key (ID) of the choice reached by moving right from
                this choice, or None.
            leftLink: Key (ID) of the choice reached by moving left from this
                choice, or None.

        Returns:
            None
        """
        self.inactiveMap = PrintMap(inactiveMapData)
        if activeMapData == None:
            self.activeMap = copy.deepcopy(PrintMap(inactiveMapData))
            self.activeMap.bold()
        else:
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
    """A menu composed of multiple `Choice` overlays on top of a base map.

    `Menu` extends `PrintMap` and overlays each `Choice`'s inactive or
    active visual representation at the choice's configured position. The
    menu tracks which choice is currently selected by `position`.
    """
    def __init__(self, mapData, choices:dict[Choice], startID):
        """Initialize a `Menu` and overlay its choices.

        Args:
            mapData (list|dict|PrintMap): Base map data for the menu (2D
                list or coordinate dict) or a `PrintMap`.
            choices (dict[Choice]): Mapping of choice IDs to `Choice`
                instances.
            startID: The ID of the initially selected choice.

        Returns:
            None
        """
        if type(mapData) == PrintMap:
            mapData = mapData.map
        super().__init__(mapData)
        for choice in choices:
            target = choices[choice]
            if choice == startID:
                self.overlay(target.activeMap, target.position)
            else:
                self.overlay(target.inactiveMap, target.position)
            
        self.position = startID
        self.default = startID
        self.choices = choices

    def changePosition(self, direction:str) -> None:
        """Move the menu selection in the given direction.

        The method checks the currently selected `Choice`'s navigation links
        and updates the menu to show the newly selected choice as active.

        Args:
            direction (str): Direction to move the selection (one of
                "up", "down", "left", "right" or WASD single-letter
                inputs). The input will be normalized.

        Returns:
            None: If the current choice has no link in the given direction,
            the method returns without changing state.
        """
        direction = normalizeDirection(direction)
        
        currentChoice = self.choices[self.position]
        targetChoiceKey = currentChoice.links[direction]

        if targetChoiceKey == None:
            return None
        
        targetChoice = self.choices[targetChoiceKey]
        self.position = targetChoiceKey

        self.overlay(targetChoice.activeMap, targetChoice.position)
        self.overlay(currentChoice.inactiveMap, currentChoice.position)

    def setPosition(self, changePosition:str) -> None:
        self.overlay(self.choices[self.position].inactiveMap, self.choices[self.position].position)
        self.position = changePosition
        self.overlay(self.choices[self.position].activeMap, self.choices[self.position].position)

class TileMap:
    """A grid of reusable tiles that can be converted into a printable map.

    `TileMap` represents a larger map assembled from smaller `PrintMap`
    tiles. Each logical map cell stores a `PrintMap` tile of fixed
    `tileDimensions`. The `getPrintMap` method composes the full character
    grid from the tile instances.
    """
    def __init__(self, mapDimensions:list[int], tileDimensions:list[int], tile:PrintMap = None) -> None:
        """Create a `TileMap` with the given map and tile dimensions.

        Args:
            mapDimensions (list[int]): Two-element [width, height] number of
                tiles horizontally and vertically.
            tileDimensions (list[int]): Two-element [width, height] size of
                each tile in characters.
            tile (PrintMap, optional): Default tile to populate the map with.
                If omitted, a blank tile of `tileDimensions` is used.

        Returns:
            None
        """
        
        if tile == None:
            tile = createBlankMap(tileDimensions)

        tile.ID = 0
        tile.type = "ground"
        
        self.map = {}
        for x in range(1, mapDimensions[0] + 1):
            for y in range(1, mapDimensions[1] + 1):
                self.map[vectorToCords([x, y])] = tile

        self.defaultTile = tile
        self.tileDimensions = tileDimensions
        self.mapDimensions = mapDimensions

    def line(self, points:list[list[int]], tile:PrintMap) -> None:
        """Place a `tile` along a straight line of tile coordinates.

        The `points` argument is a pair of tile-grid coordinates (each a
        two-element [x, y] list) that define the ends of a straight
        horizontal or vertical line. The method replaces the tiles along the
        line with the provided `tile` instance.

        Args:
            points (list[list[int]]): [[x1, y1], [x2, y2]] tile-grid endpoints.
            tile (PrintMap): Tile to place along the line.

        Raises:
            Exception: If the provided tile size doesn't match existing tiles
                or the points don't form a straight horizontal/vertical line.
        """

        tile.ID = -1
        tile.type = "wall"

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

    def boundry(self, tile:PrintMap) -> None:
        """Add a rectangular boundary of `wallTile` around the tile grid.

        This convenience method places `wallTile` along the four edges of the
        tile grid to form a border.

        Args:
            wallTile (PrintMap): Tile to use when drawing the boundary.

        Returns:
            None
        """
        tile.ID = -1
        tile.type = "wall"

        self.line([[1, 1], [self.mapDimensions[0] , 1]], tile)
        self.line([[1, 1], [1, self.mapDimensions[1]]], tile)
        self.line([self.mapDimensions, [self.mapDimensions[0], 1]], tile)
        self.line([[1, self.mapDimensions[1]], self.mapDimensions], tile)

    def fixWalls(self, wallSet:dict):
        for cords in self.map.keys():
            if self.map[cords].type != "wall":
                continue

            vectorCords = cordsToVector(cords)
            wallCode = ""
            for alter in [[0, -1], [1, 0], [0, 1], [-1, 0]]:
                targetPos = [vectorCords[0] + alter[0], vectorCords[1] + alter[1]]
                targetPos = vectorToCords(targetPos)

                try:
                    targetTile = self.map[targetPos]
                    if targetTile.type == "wall":
                        wallCode += "1"
                    else:
                        wallCode += "0"

                except KeyError:
                    wallCode += "0"
                
            self.map[cords] = wallSet[wallCode]
            self.map[cords].type = "wall"

    def getPrintMap(self) -> PrintMap:
        """Compose and return a `PrintMap` representing the full character map.

        This method expands the tile grid so that each tile's characters are
        placed into a single large coordinate-keyed dict which is then used to
        construct and return a `PrintMap` of the combined map.

        Returns:
            PrintMap: The composed character map covering all tiles.
        """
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

    def specialTile(self, tile:PrintMap, position:list[int], tileType:str, tileID:int) -> None:
        tile.ID = tileID
        tile.type = tileType
        self.map[vectorToCords(position)] = tile

    def centerPrintMap(self, center:list[int], radius:int, centerTile:PrintMap = None) -> PrintMap:
        copiedTileMap = copy.deepcopy(self)
        if centerTile != None:
            copiedTileMap.map[vectorToCords(center)] = centerTile
        tempMap = copiedTileMap.getPrintMap()

        if center[0] - radius > 1:
            tempMap.remove("left", (center[0] - (radius + 1)) * self.tileDimensions[0])
        elif center[0] - radius < 1:
            tempMap.add("left", (radius - center[0] + 1) * self.tileDimensions[0], " ")

        if center[1] - radius > 1:
            tempMap.remove("up", (center[1] - (radius + 1)) * self.tileDimensions[1])
        elif center[1] - radius < 1:
            tempMap.add("up", (radius - center[1] + 1) * self.tileDimensions[1], " ")

        if center[0] + radius < self.mapDimensions[0]:
            tempMap.remove("right", (self.mapDimensions[0] - (center[0] + radius)) * self.tileDimensions[0])
        elif center[0] + radius > self.mapDimensions[0]:
            tempMap.add("right", (radius + center[0] - self.mapDimensions[0]) * self.tileDimensions[0], " ")
        
        if center[1] + radius < self.mapDimensions[1]:
            tempMap.remove("down", (self.mapDimensions[1] - (center[1] + radius)) * self.tileDimensions[1])
        elif center[1] + radius > self.mapDimensions[1]:
            tempMap.add("down", (radius + center[1] - self.mapDimensions[1]) * self.tileDimensions[1], " ")

        return tempMap

    def __str__(self):
        self.getPrintMap().print()
        return ""

    