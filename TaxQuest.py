import TerminalWiz as twiz
import assets
import copy
import time

def handleMenu(menu:twiz.Menu, setPosition = None) -> str:
    if setPosition == None:
        menu.setPosition(menu.default)
    else:
        menu.setPosition(setPosition)

    menu.print()

    while 1==1:
        user = input()
        user = user.lower()

        if user == "f":
            return menu.position

        user = twiz.normalizeDirection(user)
        if user != None:
            menu.changePosition(user)
            menu.print()

class DialougeTree:
    def __init__(self, dialougeData:dict, background:twiz.PrintMap, textSpeed:float):
        self.data = dialougeData
        self.base = background
        self.base.overlay(assets.DIALOUGE_BOX, [1, 20])
        self.textSpeed = textSpeed

    def activate(self, playerName):
        currentTextBox = self.data[1]
        currentID = 1
        while 1==1:
            dialougeMap = copy.deepcopy(self.base)
            if currentTextBox.name == "player":
                dialougeMap.overlay(twiz.PrintMap([playerName]), [2, 21])
            else:
                dialougeMap.overlay(twiz.PrintMap([currentTextBox.name]), [2, 21])
            dialougeMap.print()

            for y in range(0, len(currentTextBox.text)):
                for x in range(0, len(currentTextBox.text[y])):
                    time.sleep(self.textSpeed * currentTextBox.speedMult)
                    dialougeMap.map[twiz.vectorToCords([x + 2, 23 + y])] = currentTextBox.text[y][x]
                    dialougeMap.print()
                    if currentTextBox.text[y][x] in [".", "?", "!"]:
                        time.sleep(self.textSpeed * 1.5 * currentTextBox.speedMult)

            if type(currentTextBox.options) == list:
                optionList = []
                for i in range(0, 2):
                    temp = copy.deepcopy(assets.DIALOUGE_OPTION)
                    line = currentTextBox.options[i]
                    if len(line) > 17:
                        raise Exception("Dialouge options must be less than 17 characters.")
                    for char in range(0, len(line)):
                        temp.map[twiz.vectorToCords([char + 2, 2])] = line[char]
                    optionList.append(temp)
                
                tempMenu = twiz.Menu(dialougeMap, {
                    "1": twiz.Choice(optionList[0].map, None, [31, 17], upLink="2", downLink="2"),
                    "2": twiz.Choice(optionList[1].map, None, [31, 14], upLink="1", downLink="1")
                }, "1")

                user = handleMenu(tempMenu)

                if user == "1":
                    nextLink = currentTextBox.link[0]
                elif user == "2":
                    nextLink = currentTextBox.link[1]
                

            elif currentTextBox.options == None and not currentTextBox.noSkip:
                dialougeMap.map[twiz.vectorToCords([48, 27])] = "▼"
                dialougeMap.print()
                input()
                nextLink = currentTextBox.link

            elif currentTextBox.noSkip:
                nextLink = currentTextBox.link
            
            else:
                input("what the fuck?")

            if nextLink == None:
                return currentID
            currentTextBox = self.data[nextLink]
            currentID = nextLink

class Attack:
    def __init__(self):
        pass

class CombatStats:
    def __init__(self, name:str, strength:int, special:int, maxResources:int, vitality:int, skill:int, attackList:list):
        self.name = name
        self.strength = strength
        self.special = special
        self.maxResources = maxResources
        self.resources = maxResources
        self.vitality = vitality
        self.skill = skill
        self.attackList = attackList

gameState = "movement"
currentMenu = "title screen"
currentMap = assets.MAPS["player house"]
currentMapName = "player house"
playerPosition = [2, 2]
currentScreen = copy.deepcopy(assets.BLANK_SCREEN)
textSpeed = 0
playerName = "Ledor"
playerDirection = "down"
menuStartPos = None

while 1==1:
    match gameState:
        case "menu":
            user = handleMenu(assets.MENUS[currentMenu], menuStartPos)
            match currentMenu:
                case "title screen":
                    match user:
                        case "start":
                            pass
                        case "new":
                            gameState = "dialouge"
                            dialougeName = "fairy 1"
                        case "exit":
                            print("Quitting program.")
                            quit(0)
                
                case "menu screen":
                    match user:
                        case "status":
                            pass
        
        case "dialouge":
            currentDialouge = DialougeTree(assets.DIALOUGES[dialougeName], copy.deepcopy(currentScreen), textSpeed)
            user = currentDialouge.activate(playerName)
            match dialougeName:
                case "fairy 1":
                    dialougeName = "fairy 2"
                    currentScreen = assets.MAPS["player house"].centerPrintMap([2, 2], 3)
                
                case "fairy 2":
                    while 1==1:
                        user = input("Please sign here -> ")
                        if len(user) > 5:
                            print("That didn't fit on the line...")
                            continue
                        if user == "":
                            user = "Ledor"
                        playerName = user
                        break
                    dialougeName = "fairy 3"
                
                case "fairy 3":
                    gameState = "movement"

                case "player bed":
                    if user == 2:
                        assets.BLANK_SCREEN.print()
                        time.sleep(2)
                        print("boo")
                        input()
                
        case "movement":
            currentMap = assets.MAPS[currentMapName]
            skipToMenu = False
        
            while 1==1: #Handling movement
                match playerDirection:
                    case "up":
                        playerSprite = assets.TILES["player up"]
                    case "right":
                        playerSprite = assets.TILES["player right"]
                    case "down":
                        playerSprite = assets.TILES["player down"]
                    case "left":
                        playerSprite = assets.TILES["player left"]
                
                currentScreen = currentMap.centerPrintMap(playerPosition, 3, playerSprite)
                currentScreen.print()

                user = input().lower()
                targetDirection = twiz.normalizeDirection(user)
                
                if targetDirection != None:
                    playerDirection = targetDirection
                    alter = twiz.directionAlter(targetDirection)

                    targetCords = [playerPosition[0] + alter[0], playerPosition[1] + alter[1]]
                    targetTile = currentMap.map[twiz.vectorToCords(targetCords)]

                    if targetTile.type == "wall" or targetTile.type == "interact":
                        continue
                    
                    if targetTile.type == "pressure":
                        break

                    playerPosition = targetCords

                elif user == "f":
                    alter = twiz.directionAlter(playerDirection)
                    targetCords = [playerPosition[0] + alter[0], playerPosition[1] + alter[1]]
                    targetTile = currentMap.map[twiz.vectorToCords(targetCords)]
                    if targetTile.type == "interact":
                        break

                elif user == "m" or user == "menu":
                    skipToMenu = True
                    break

            if skipToMenu:
                currentMenu = "main menu"
                gameState = "menu"
                continue

            match currentMapName:
                case "player house":
                    if targetTile.ID == 1:
                        gameState = "dialouge"
                        dialougeName = "player bed"

                    elif targetTile.ID == 2:
                        gameState = "dialouge"
                        dialougeName = "fairy 1"

