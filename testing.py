import TerminalWiz as twiz

menuThing = twiz.Menu([" | "], {
    1: twiz.Choice([" "], ["A"], [1, 1], rightLink=2),
    2: twiz.Choice([" "], ["B"], [3, 1], leftLink=1)
}, 1)
print(menuThing)

while 1==1:
    user = input()
    menuThing.changePosition(user)
    menuThing.print()


    





