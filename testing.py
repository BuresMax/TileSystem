import tiles

TILE_DICT = {
    "player left": tiles.Tile([
        "  O   ",
        " /|\\  ",
        " / \\  "
    ]),
    "player right": tiles.Tile([
        "   O  ",
        "  /|\\ ",
        "  / \\ "
    ]),
    "grass": tiles.Tile([
        "◠ ◠ ◠ ",
        "      ",
        " ◠ ◠ ◠"
    ])
}

map = tiles.Map([5, 5], {}, TILE_DICT["grass"])
playerPos = [1, 1]
playerSprite = TILE_DICT["player right"]
map.print(playerPos, 2, playerSprite)

while 1==1:
    user = input()

    try:
        user = tiles.Direction(user)
    except:
        print("Invalid input.")
        continue

    targetTilePos = [playerPos[0] + user.alter[0], playerPos[1] + user.alter[1]]

    if map.checkIfClear(targetTilePos):
        playerPos = targetTilePos
    else:
        continue

    if playerSprite == TILE_DICT["player right"] and user.name == "left":
        playerSprite = TILE_DICT["player left"]
    
    elif playerSprite == TILE_DICT["player left"] and user.name == "right":
        playerSprite = TILE_DICT["player right"]

    map.print(playerPos, 2, playerSprite)
    print(playerPos)


