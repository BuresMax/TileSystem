import TerminalWiz as twiz

#------------------
#------------------
#------------------
#Misc starts here

#-----------------
#Blank screen
blank = []
for y in range(0, 28):
    dump = ""
    for x in range(0, 49):
        dump += " "
    blank.append(dump)
BLANK_SCREEN = twiz.PrintMap(blank)

#------------------
#Basic wall set
BASIC_WALL = {
    "0000": twiz.PrintMap([
        "┌─────┐",
        "│     │",
        "│     │",
        "└─────┘"
    ]),
    "1000": twiz.PrintMap([
        "│     │",
        "│     │",
        "│     │",
        "└─────┘"
    ]), "0100": twiz.PrintMap([
        "┌──────",
        "│      ",
        "│      ",
        "└──────"
    ]), "0010": twiz.PrintMap([
        "┌─────┐",
        "│     │",
        "│     │",
        "│     │"
    ]), "0001": twiz.PrintMap([
        "──────┐",
        "      │",
        "      │",
        "──────┘"
    ]), "1100": twiz.PrintMap([
        "│     └",
        "│      ",
        "│      ",
        "└──────"
    ]), "1010": twiz.PrintMap([
        "│     │",
        "│     │",
        "│     │",
        "│     │"
    ]), "1001": twiz.PrintMap([
        "┘     │",
        "      │",
        "      │",
        "──────┘"
    ]), "0110": twiz.PrintMap([
        "┌──────",
        "│      ",
        "│      ",
        "│     ┌"
    ]), "0101": twiz.PrintMap([
        "───────",
        "       ",
        "       ",
        "───────"
    ]), "0011": twiz.PrintMap([
        "──────┐",
        "      │",
        "      │",
        "┐     │"
    ]), "1110": twiz.PrintMap([
        "│     └",
        "│      ",
        "│      ",
        "│     ┌"
    ]), "1101": twiz.PrintMap([
        "┘     └",
        "       ",
        "       ",
        "───────"
    ]), "1011": twiz.PrintMap([
        "┘     │",
        "      │",
        "      │",
        "┐     │"
    ]), "0111": twiz.PrintMap([
        "───────",
        "       ",
        "       ",
        "┐     ┌"
    ]), "1111": twiz.PrintMap([
        "┘     └",
        "       ",
        "       ",
        "┐     ┌"
    ])
}

#------------------
#Dialouge assets
DIALOUGE_BOX = twiz.PrintMap([
    "┌───────────────────┬───────────────────────────┐",
    "│                   │                           │",
    "├───────────────────┘                           │",
    "│                                               │",
    "│                                               │",
    "│                                               │",
    "│                                               │",
    "│                                               │",
    "└───────────────────────────────────────────────┘"
])

DIALOUGE_OPTION = twiz.PrintMap([
    "┌─────────────────┐",
    "│                 │",
    "└─────────────────┘" 
])

#--------------------
#--------------------
#--------------------
#Menus start here
MENUS = {}

#------------
#Title Screen
temp = twiz.createBlankMap([8, 6])
temp.overlay(twiz.PrintMap([" Tax ", "Quest"]), [1, 1])
MENUS["title screen"] = twiz.Menu(temp,{
    "start": twiz.Choice(["Start   "], ["-> Start"], [1, 4], downLink="new", upLink="exit"),
    "new": twiz.Choice(["New   "], ["-> New"], [1, 5], downLink="exit", upLink="start"),
    "exit": twiz.Choice(["Exit   "], ["-> Exit"], [1, 6], downLink="start", upLink="new")
},"start")

#-------------
#Main menu
temp = twiz.createBlankMap([49, 28])
temp.overlay(twiz.PrintMap([
    "┌──────────┐",
    "│          │",
    "│          │",
    "│          │",
    "│          │",
    "│          │",
    "│          │",
    "└──────────┘"
]), [1, 1])
MENUS["main menu"] = twiz.Menu(temp, {
    "status": twiz.Choice(["Status   "], ["-> Status"], [2, 2], upLink="options", downLink="equip"),
    "equip": twiz.Choice(["Equip   "], ["-> Equip"], [2, 3], upLink="status", downLink="item"),
    "item": twiz.Choice(["Item   "], ["-> Item"], [2, 4], "equip", "quests"),
    "quests": twiz.Choice(["Quests   "], ["-> Quests"], [2, 5], "item", "map"),
    "map": twiz.Choice(["Map   "], ["-> Map"], [2, 6], "quests", "options"),
    "options": twiz.Choice(["Options   "], ["-> Options"], [2, 7], "map", "status")
}, "status")

#---------------
#---------------
#---------------
#Tiles start here
TILES = {}

#---------------
#Floor boards
TILES["boards"] = twiz.PrintMap([
    "─┴───┬─",
    "─┬───┴─",
    "─┴───┬─",
    "─┬───┴─"
])

#---------------
#Blank wall
TILES["blank wall"] = twiz.PrintMap([
    "┌─────┐",
    "│     │",
    "│     │",
    "└─────┘"
])

#---------------
#Bed
TILES["left bed"] = twiz.PrintMap([
    "   ┌───",
    "   │   ",
    "   │   ",
    "   └───"
])

TILES["right bed"] = twiz.PrintMap([
    "────┐  ",
    "   ▯│  ",
    "   ▯│  ",
    "────┘  "
])

#---------------
#Player sprites
TILES["player up"] = twiz.PrintMap([
    "   O   ",
    "  /|\\  ",
    "  / \\  ",
    "       "
])

TILES["player down"] = twiz.PrintMap([
    "       ",
    "   O   ",
    "  /|\\  ",
    "  / \\  "
])

TILES["player right"] = twiz.PrintMap([
    "       ",
    "    O  ",
    "   /|\\ ",
    "   / \\ "
])

TILES["player left"] = twiz.PrintMap([
    "       ",
    "  O    ",
    " /|\\   ",
    " / \\   "
])
#----------------
#----------------
#----------------
#Maps start here
MAPS = {}
#----------------
#Start house
temp = twiz.TileMap([5, 5], [7, 4], TILES["boards"])
temp.boundry(TILES["blank wall"])
temp.specialTile(TILES["left bed"], [3, 2], "interact", 1)
temp.specialTile(TILES["right bed"], [4, 2], "interact", 1)
temp.specialTile(twiz.createBlankMap([7, 4]), [3, 5], "pressure", 2)
temp.fixWalls(BASIC_WALL)
MAPS["player house"] = temp

#----------------
#----------------
#----------------
#Dialouge starts here
class TextBox:
    def __init__(self, text:list[str], name:str, link, options:list[str] = None, noSkip:bool = False, speedMult:float = 1):
        if len(text) > 5:
            raise Exception("There is a limit of 5 lines.")
        for line in text:
            if len(line) > 47:
                raise Exception("Lines must be less than 48 characters long.")
        if len(name) > 19:
            raise Exception("Names have a limit of 19 characters.")
        
        self.text = text
        self.link = link
        self.options = options
        self.name = name
        self.noSkip = noSkip
        self.speedMult = speedMult

DIALOUGES = {}

#---------------
#Fairy start
DIALOUGES["fairy 1"] = {
    1: TextBox(["Wake up..."], "???", 2),
    2: TextBox(["You need to wake up...", "Please..."], "???", [3, 4], ["Who are you?", "A little longer.."]),
    3: TextBox(["I'm your employer!", "Get up you lazy bum!"], "???", None),
    4: TextBox(["GET UP OR YOU'RE FIRED!!!"], "???", None, speedMult=.5)
}

DIALOUGES["fairy 2"] = {
    1: TextBox(["Ugh, Finally!", "I thought you would never get up!"], "Fairy", 2, speedMult=.75),
    2: TextBox(["It's a fairy you recognize, they work for the", "kingdom, like you. Seems they came to wake", "you up for work.", "She does not look happy."], "", 3),
    3: TextBox(["You still need to clock in for the day.", "Your pay will be docked for being late,", "you know. Sign here, please."], "Fairy", 4, speedMult=.75),
    4: TextBox(["The fairy thrusts a pen and a small clipboard", "in your face. There's a space to sign your", "name, but it's so small, so you can only fit", "about 5 characters. Stupid fairies.", "Let's see here..."], "", None, noSkip=True)
}

DIALOUGES["fairy 3"] = {
    1: TextBox(["Thank you. You have 5 targe- I mean, jobs", "today. I marked them on your quest list.", "Now get to it! Those taxes won't collect", "themselves!", "See ya!"], "Fairy", 2),
    2: TextBox(["Well, I should get to work...", "I need to collect taxes from 5 people today.", "I am not getting paid enough..."], "player", 3),
    3: TextBox(["They always told me I could check my quests", "in the menu by inputting 'M', but I have", "no idea what that means."], "player", 4),
    4: TextBox(["Nothing else to do but to get to work.", "It's taxing time!"], "player", 5),
    5: TextBox(["(I can't belive I said that...)"], "player", None, speedMult=.1)
}

#---------------
#Player's bed
DIALOUGES["player bed"] = {
    1: TextBox(["It's your beloved bed, right where", "you left it.", "Rest?"], "", [2, 3], ["Nap time.", "No."]),
    2: TextBox(["You lay down for a quick nap..."], "", None),
    3: TextBox(["Too much to do!"], "", None)
}
