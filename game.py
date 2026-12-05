# =====================================================================
#  THE WARDROBE OF RICHES  (commented version)
#
#  how the file is organized, top to bottom:
#    1. imports + colors + settings
#    2. helper functions (say, gold, ask) that control how text looks
#    3. the intro and the closet-building questions (these run right
#       away when you start the program)
#    4. game data (money, clothes, listings) and small helper functions
#    5. one function for each menu option (donate, resell, shop...)
#    6. the menu, the win check, and the main game loop
#    7. the last 3 lines at the very bottom, which actually start the game
#
#  important idea: Python reads the file from top to bottom. a function
#  (anything that starts with "def") is only a recipe. it does NOT run
#  until something "calls" it by writing its name with parentheses,
#  like show_menu().
# =====================================================================

# "import" lets us use code that other people already wrote.
import time       # lets us pause (time.sleep) so the typing effect works
import random     # lets us pick random numbers (for LOVE/MEH/DISLIKE luck)
import textwrap   # lets us cut long sentences into neat short lines
import json       # turns Python lists/dictionaries into text for the web page

# "pyscript" only exists when the game runs in a web browser. there, it
# gives us "window", which lets the game update the inventory panel on
# the side of the page. in a normal terminal the import fails, so we set
# window to None and the game simply skips the panel.
try:
    from pyscript import window
except ImportError:
    window = None

# ------- colors -------
# these strings are "ANSI escape codes". when a terminal prints one, it
# doesn't show any text, it just switches the color of whatever is
# printed AFTER it. "\033" is the invisible "escape" character that
# starts the code.

PINK = "\033[95m"
PURPLE = "\033[35m"
GOLD = "\033[93m"
WHITE = "\033[97m"    # not used anywhere right now
BLUE = "\033[94m"
GREEN = "\033[92m"    # not used anywhere right now
RESET = "\033[0m"     # turns off all colors/styles (back to normal)
ITALIC = "\033[3m"
BOLD = "\033[1m"

# settings you can tweak. they are written in CAPITALS because that is
# the Python habit for values that never change while the game runs.
TYPE_SPEED = 0.05   # seconds per letter (lower = faster typing)
WRAP_WIDTH = 60     # how wide a paragraph gets before it wraps


# ------- how the computer talks -------
# every spoken paragraph starts with "-- " and the following lines are
# indented 3 spaces so they line up right under the first word.
# a "\n" at the start or end of the text adds blank lines before or after.

# gold() doesn't print anything. it just wraps a piece of text in two
# invisible "marker" characters: \x01 means "gold starts here" and
# \x02 means "gold ends here". say() (below) looks for those markers
# and swaps them for the real gold color codes. we can't put GOLD
# directly into the text, because textwrap would count the invisible
# color codes as letters and wrap the lines too early.
def gold(text):
    return "\x01" + text + "\x02"


# say() is the most important helper. every pink sentence in the game
# goes through it.
#   text        = what to say
#   color       = the text color (pink unless told otherwise)
#   italic      = True makes the text slanted
#   instant     = True prints all at once (no typing effect). used for
#                 menus and lists, because typing them would be slow
#   indent_only = True starts the first line with 3 spaces instead of
#                 "-- " (used for lines that belong under a "--" line)
def say(text, color=PINK, italic=False, instant=False, indent_only=False):

    # count how many "\n" (blank lines) are at the START of the text.
    # lstrip("\n") removes them, so the difference in length = how many.
    lead = len(text) - len(text.lstrip("\n"))

    # same idea for the END of the text
    trail = len(text) - len(text.rstrip("\n"))

    # the text with those leading/trailing "\n" removed. we handle them
    # ourselves below so they don't get mixed into the wrapping.
    body = text.strip("\n")

    # what the first line starts with
    first = "   " if indent_only else "-- "

    # textwrap.fill cuts the text into lines no longer than WRAP_WIDTH.
    #   initial_indent    = what the FIRST line starts with
    #   subsequent_indent = what every OTHER line starts with
    # this is what makes the wrapped lines line up under the first word.
    # note: any "\n" in the MIDDLE of text gets turned into a space,
    # which is why "\n" only works at the start or end of a say().
    wrapped = textwrap.fill(
        body,
        width=WRAP_WIDTH,
        initial_indent=first,
        subsequent_indent="   "
    )

    # the color (and italic, if asked for) that this paragraph uses
    style = color + (ITALIC if italic else "")

    # print the blank lines that were at the start of the text.
    # "\n" * 2 means "\n\n". end="" means "don't add an extra newline".
    print("\n" * lead, end="")

    # switch the terminal to our color. everything printed after this
    # shows up in that color until we RESET.
    print(style, end="", flush=True)

    if instant:
        # swap the invisible markers for real colors:
        #   \x01 -> GOLD
        #   \x02 -> RESET + style (turn gold off, go back to pink)
        out = wrapped.replace("\x01", GOLD).replace("\x02", RESET + style)
        print(out, end="", flush=True)

    else:
        # typing effect: print one letter at a time with a tiny pause.
        # flush=True forces each letter onto the screen right away
        # (otherwise Python may hold them back and show them in a clump)
        for letter in wrapped:

            # gold marker: switch to gold, but don't pause for it,
            # because the marker isn't a real visible letter
            if letter == "\x01":
                print(GOLD, end="", flush=True)

            # end-of-gold marker: go back to the paragraph's color
            elif letter == "\x02":
                print(RESET + style, end="", flush=True)

            # a normal letter: print it, then wait a moment
            else:
                print(letter, end="", flush=True)
                time.sleep(TYPE_SPEED)

    # turn the color off, then print the line break that ends the
    # paragraph plus any trailing blank lines
    print(RESET + "\n" * (trail + 1), end="", flush=True)


# ------- where the player types (blue) -------
# ask() shows a blue prompt and returns whatever the player types.
# using it everywhere means every place the player types is blue.

def ask(prompt):

    # input() shows the prompt in blue, then waits for the player to
    # type something and press ENTER. since we never reset the color,
    # what they type is blue too.
    # (the prompt goes INSIDE input() instead of being printed first,
    # because the browser version of the terminal redraws the typing
    # line and would erase a prompt that was printed separately)

    # right before the player types is a good moment to refresh the
    # inventory panel, since every change to the game happens before
    # the next question is asked (does nothing in a normal terminal)
    update_side_panel()

    answer = input(BLUE + prompt)

    # now that they're done, turn the color back to normal
    print(RESET, end="", flush=True)

    # send the typed text back to whoever called ask()
    return answer


# ------- the inventory panel (web version only) -------
# sends the current money, day, clothes and listings to the web page,
# which shows them in the panel next to the game. it uses variables
# (money, clothes, ...) that are created further down the file. that's
# fine, because this function only runs after they exist.

def update_side_panel():

    # in a normal terminal there is no web page, so do nothing
    if window is None:
        return

    # one dictionary holding everything the panel shows
    state = {
        "money": money,
        "space": len(clothes),
        "max_clothes": max_clothes,
        "day": game_day,
        "clothes": clothes,
        "listings": [
            {
                "name": listing["item"]["name"],
                "price": listing["price"],
                "days_left": listing["days_left"]
            }
            for listing in pending_listings
        ]
    }

    # json.dumps turns the dictionary into text, which the page's
    # updateInventory() function (in index.html) reads and displays
    window.updateInventory(json.dumps(state))


# ------- intro -------
# the animated gold title

def sparkle_title():

    title = "WARDROBE OF RICHES"
    sparkles = "✦ ✧ ✦"

    # loop once for every letter in the title (plus one extra so the
    # last frame shows the whole title). i = how many letters to show.
    for i in range(len(title) + 1):

        # "\033[2J" clears the screen and "\033[H" moves the cursor to
        # the top left. then 4 blank lines push the title down a bit.
        print("\033[2J\033[H" + "\n\n\n\n", end="", flush=True)

        # title[:i] means "the first i letters of the title", so the
        # title grows one letter at a time, with sparkles after it
        print(
            GOLD + BOLD + title[:i] + " " + sparkles + RESET,
            end="",
            flush=True
        )

        time.sleep(0.1)

    # final title without sparkles

    print("\033[2J\033[H" + "\n\n\n\n", end="", flush=True)
    print(GOLD + BOLD + title + RESET)

    time.sleep(1.5)


# ---- these lines are NOT inside a function, so they run immediately
# ---- when you start the program (this is the intro) ----

print()   # one blank line

say("hey hey hey! welcome to the\n")
time.sleep(0.7)   # pause for 0.7 seconds

sparkle_title()

say("\nhere, you can maximize your spending abilities through "
    "reselling things you no longer want or need, and curating "
    "the wardrobe of your dreams", instant=False)
# (python glues strings that sit next to each other into one string,
# which is why the quotes above can be split across several lines)

# ------- the starting inventory -------
# these are "global variables": values the whole program shares and
# changes as the game goes on.

money = 20                # how much money the player has
clothes = []              # a list of every clothing item the player owns
pending_listings = []     # a list of items currently listed for sale
game_day = 0              # which day the game is on
max_clothes = 25          # the most items the player can own
min_clothes = 10          # the fewest items the player can own


# asks the player to type in some clothes.
#   feeling = "LOVE", "MEH", or "DISLIKE"
#   amount  = how many items to ask for
def add_starting_clothes(feeling, amount):

    # a "dictionary": a lookup table. give it a key (like "LOVE") and
    # it gives back the matching value (the sentence ending)
    descriptions = {
        "LOVE": "that you absolutely love!",
        "MEH": "that you feel MEH about.",
        "DISLIKE": "that you dislike."
    }

    # str(amount) turns the number into text so it can be glued onto
    # the sentence with +. descriptions[feeling] looks up the ending.
    say("\nwhat clothes do you " + feeling + "? enter " + str(amount)
        + " clothing items " + descriptions[feeling] + "\n")

    # repeat once for each item. i counts 0, 1, 2...
    for i in range(amount):

        # i + 1 so the player sees "item 1" instead of "item 0".
        # .strip() removes extra spaces from both ends of what they typed
        item_name = ask("enter clothing item " + str(i + 1) + ": ").strip()

        # if they typed nothing (just pressed ENTER), item_name is ""
        # and this loop keeps asking until they type something
        while item_name == "":

            say("\nplease enter a clothing item!\n")

            item_name = ask(
                "enter clothing item " + str(i + 1) + ": "
            ).strip()

        # each clothing item is a dictionary with 3 pieces of info.
        # .append adds it to the end of the clothes list.
        clothes.append({
            "name": item_name,       # what the player called it
            "feeling": feeling,      # LOVE, MEH, or DISLIKE
            "listed": False          # is it currently listed for sale?
        })

    say("\nyour " + feeling + " items have been added!")


# ---- these also run right away: the closet-building part ----

say("let's start by building your closet!\n")

time.sleep(1)

add_starting_clothes("LOVE", 3)       # 3 + 6 + 6 = 15 starting items
add_starting_clothes("MEH", 6)
add_starting_clothes("DISLIKE", 6)


# ------- count clothing feelings -------
# counts how many items are LOVE, MEH, and DISLIKE.

def count_feelings():

    # three counters that start at zero
    love = 0
    meh = 0
    dislike = 0

    # look at every item in the closet, one at a time
    for item in clothes:

        # item["feeling"] reads the "feeling" piece of that item's
        # dictionary. == checks if two things are equal.
        if item["feeling"] == "LOVE":
            love += 1        # += 1 means "add 1 to it"

        elif item["feeling"] == "MEH":
            meh += 1

        elif item["feeling"] == "DISLIKE":
            dislike += 1

    # a function can send back several values at once
    return love, meh, dislike


# ------- the running inventory (purple box) -------

BOX_WIDTH = 48   # total width of the box, in characters


# builds ONE row of the box, like "| money: $20          |"
def box_row(text=""):

    # text.ljust(44) pads the text with spaces on the right until it
    # is 44 characters long, so the right-hand "|" always lines up.
    # (48 total - 4 for the "| " and " |" on the sides = 44)
    return "| " + text.ljust(BOX_WIDTH - 4) + " |"


def show_inventory():

    # get the three counts. this "unpacks" the 3 returned values into
    # 3 separate variables.
    love, meh, dislike = count_feelings()

    # "-" * 48 repeats the dash 48 times to make the top/bottom edge
    border = "-" * BOX_WIDTH

    # a list holding every line of the box, in order, top to bottom
    rows = [
        border,
        box_row("your inventory:"),
        box_row(),                      # empty row (a gap)
        box_row("money: $" + str(money)),
        box_row("wardrobe space: " + str(len(clothes)) + "/" + str(max_clothes)),
        box_row("day: " + str(game_day)),
        box_row(),
        box_row("LOVE: " + str(love)),
        box_row("MEH: " + str(meh)),
        box_row("DISLIKE: " + str(dislike)),
        border
    ]

    # "\n".join(rows) glues all the rows together with a line break
    # between each one. the whole box is printed in purple.
    print("\n" + PURPLE + "\n".join(rows) + RESET + "\n")

    # keep the web page's inventory panel in sync too (this matters at
    # the very end of the game, when no more questions are asked)
    update_side_panel()


# ------- viewing the closet -------
# menu option e: lists every item, grouped by feeling.

def view_closet():

    say("\nyour wardrobe:\n", instant=True)

    # go through the three groups in this order
    for feeling in ["LOVE", "MEH", "DISLIKE"]:

        say("your " + feeling + " items:", instant=True)

        # a counter for numbering the items 1, 2, 3 within this group
        number = 1

        for item in clothes:

            # only show items that belong to the group we're on
            if item["feeling"] == feeling:

                # a one-line if/else: if the item is listed, add the
                # tag, otherwise add nothing (an empty string)
                status = " [LISTED FOR SALE]" if item["listed"] else ""

                say(str(number) + ". " + item["name"] + status,
                    instant=True, indent_only=True)

                number += 1

        # if number is still 1, we never found an item in this group
        if number == 1:
            say("no items!", instant=True, indent_only=True)

        print()   # blank line between groups

    # waits for the player to press ENTER (we ignore what they type)
    ask("press ENTER to return to menu...")


# ------- game directions -------
# prints the rules. it's long but simple: lots of say() calls with
# pauses between sections.

def show_rules():

    say("\nlet's begin!\n")
    say("your goal:")
    say("have zero DISLIKE clothing items", indent_only=True)
    say("have more LOVE items than MEH items", indent_only=True)
    say("keep at least " + str(min_clothes) + " clothing items",
        indent_only=True)
    say("without exceeding " + str(max_clothes) + " clothing items\n",
        indent_only=True)

    time.sleep(2)   # pause 2 seconds so the player can read

    say("your 4 options:\n")

    say("a) donation!")
    say("give away clothing items you no longer want. you will not "
        "receive money, but you will have more closet space.\n",
        indent_only=True)

    time.sleep(2)

    say("b) reselling!")
    say("sell your unwanted clothing to earn money. when writing up your "
        "listing, you can answer up to 20 questions about your item. "
        "the number of questions answered determines how much money you "
        "earn. the total number of characters you write (not counting "
        "spaces) determines how long your item takes to sell. every "
        "listing will eventually sell!", indent_only=True)

    say("\nselling price breakdown:")
    say("1-4 questions: $10", indent_only=True)
    say("5-8 questions: $12", indent_only=True)
    say("9-12 questions: $15", indent_only=True)
    say("13-16 questions: $18", indent_only=True)
    say("17-19 questions: $22", indent_only=True)
    say("20 questions: $25", indent_only=True)

    say("\nselling time breakdown:")
    say("0-49 characters: 7 days", indent_only=True)
    say("50-99 characters: 6 days", indent_only=True)
    say("100-149 characters: 5 days", indent_only=True)
    say("150-199 characters: 4 days", indent_only=True)
    say("200-249 characters: 3 days", indent_only=True)
    say("250-299 characters: 2 days", indent_only=True)
    say("300+ characters: 1 day\n", indent_only=True)

    time.sleep(2)

    say("c) shopping!")
    say("purchase brand-new clothing items with prices ranging from $30 "
        "to $100. your chances of LOVING an item depend on its price:",
        indent_only=True)
    say("$80-$100: 100% LOVE", indent_only=True)
    say("$50-$79: 70% LOVE, 30% MEH", indent_only=True)
    say("$30-$49: 60% LOVE, 40% MEH\n", indent_only=True)

    time.sleep(2)

    say("d) thrifting!")
    say("purchase secondhand clothing for less with prices ranging from "
        "$10 to $35. however, note that you might DISLIKE your purchase.",
        indent_only=True)
    say("$27-$35: 50% LOVE, 50% MEH", indent_only=True)
    say("$20-$26: 40% LOVE, 45% MEH, 15% DISLIKE", indent_only=True)
    say("$10-$19: 5% LOVE, 65% MEH, 30% DISLIKE\n", indent_only=True)

    time.sleep(2)

    say("to note before you start:")
    say("you begin with $20. you can own between " + str(min_clothes) + " and "
        + str(max_clothes) + " clothing items. your inventory will update " 
        "after every action. listed clothes still count toward your closet " 
        "until they sell. ", indent_only=True)
    say("the goal isn't to own more clothes, but rather clothes you "
        "LOVE!\n", indent_only=True)

    say("good luck and have fun!")

    # "\n" at the start of the prompt adds a blank line before it
    ask("\npress ENTER to start playing...")


# ------- selecting a clothing item -------
# shows a numbered list of items and lets the player pick one.
# it's used by both donate() and resell().
#   available_items = the list of items the player may choose from
# returns the chosen item (the whole dictionary), or None if the player
# goes back. None is Python's way of saying "nothing".

def select_clothing(available_items):

    # len() = how many things are in a list. 0 means it's empty.
    if len(available_items) == 0:
        say("\nyou don't have any available clothing items!")
        return None

    print()

    # enumerate gives us two things at once for each item:
    # i (its position, starting at 0) and the item itself
    for i, item in enumerate(available_items):

        # i + 1 so the list shown to the player starts at 1
        say(str(i + 1) + ". " + item["name"] + " (" + item["feeling"] + ")",
            instant=True, indent_only=True)

    say("0. go back\n", instant=True, indent_only=True)

    # "while True" repeats forever, until a "return" or "break" ends it.
    # here it keeps asking until the player gives a valid answer.
    while True:

        choice = ask("choose an item: ").strip()

        if choice == "0":
            return None      # leaves the function right away

        # .isdigit() is True only if the text is all numbers. this
        # protects int() below from crashing on text like "abc"
        if choice.isdigit():

            number = int(choice)    # turn the text "3" into the number 3

            # chained comparison: is number between 1 and the list length?
            if 1 <= number <= len(available_items):

                # lists start counting at 0, so the player's "1" is
                # position 0, so we subtract 1
                return available_items[number - 1]

        # if we get here, the answer wasn't valid, so the loop repeats
        say("\ninvalid choice, please try again.\n")


# ------- closet limit helper -------
# items that are listed for sale WILL leave the closet, so they are
# subtracted to see how many clothes the player is really going to have.
# (listed items still count toward the closet space shown in the box.
# this number is only used to protect the 10-item minimum.)

def projected_count():

    return len(clothes) - len(pending_listings)


# ------- donating -------
# menu option a

def donate():

    # if donating would let the player end up with too few clothes,
    # stop right away. "return" leaves the function.
    if projected_count() <= min_clothes:
        say("\nyou must keep at least " + str(min_clothes)
            + " clothing items. you own " + str(len(clothes))
            + ", but " + str(len(pending_listings)) + " of them are "
            "listed for sale and will leave your closet once they sell, "
            "so you can't donate right now.")
        return

    # a "list comprehension": builds a new list containing only the
    # items that are NOT already listed for sale. (items already listed
    # can't be donated)
    available_items = [item for item in clothes if not item["listed"]]

    if not available_items:     # an empty list counts as "false"
        say("\nyou have no items available to donate!")
        return

    say("\nwhich item would you like to donate?")

    item = select_clothing(available_items)

    # the player picked "0. go back"
    if item is None:
        return

    # the item name is shown in gold. the question and the typing
    # prompt are separate because a blue prompt can't contain gold.
    say("\nare you sure you want to donate " + gold(item["name"]) + "?")
    confirm = ask("(yes/no): ").strip().lower()   # .lower() = lowercase

    if confirm == "yes":

        clothes.remove(item)     # takes the item out of the closet

        say("\nyour " + gold(item["name"]) + " has been donated! you did "
            "not earn any money, but your closet is smaller.")

        advance_day()            # donating uses up a day

    else:
        say("\ndonation cancelled.")


# ------- reselling question bank (20 questions) -------
# the questions the player answers when writing a listing. they are
# always asked in this order, starting from the top.

questions = [

    "what is the color of this item?",
    "what brand is it from?",
    "what size is this item?",
    "how old is it?",
    "how long have you had this item?",
    "what condition is it in, does it have any visible flaws?",
    "why are you selling it?",
    "how much did you originally purchase it for?",
    "how often has this item been worn?",
    "what material(s) does this item contain?",
    "how would you describe the texture of the material?",
    "how thick is the item?",
    "how long is the item?",
    "is it lightweight or heavy?",
    "what would you describe the style/genre of this item as?",
    "how would you style this item?",
    "does it have any patterns or designs?",
    "what weather is it best suited for?",
    "what other clothing items would match it?",
    "anything else a buyer should know?"

]

# len(questions) counts the list, so if you ever add or remove a
# question this number updates by itself
max_questions = len(questions)


# ------- calculate reselling price -------
# more questions answered = more money. the first "if" that is true
# wins and the function returns right there.

def calculate_selling_price(questions_answered):

    if questions_answered <= 4:
        return 10

    elif questions_answered <= 8:
        return 12

    elif questions_answered <= 12:
        return 15

    elif questions_answered <= 16:
        return 18

    elif questions_answered <= 19:
        return 22

    else:                      # only 20 is left
        return 25


# ------- calculate reselling time (characters, no spaces) -------
# more characters written = fewer days to sell.

def calculate_selling_time(total_characters):

    if total_characters < 50:
        return 7

    elif total_characters < 100:
        return 6

    elif total_characters < 150:
        return 5

    elif total_characters < 200:
        return 4

    elif total_characters < 250:
        return 3

    elif total_characters < 300:
        return 2

    else:                      # 300 or more
        return 1


# ------- create reselling listing -------
# menu option b

def resell():

    # same minimum-clothes protection as donate()
    if projected_count() <= min_clothes:
        say("\nyou must keep at least " + str(min_clothes)
            + " clothing items. you own " + str(len(clothes))
            + ", but " + str(len(pending_listings)) + " of them are "
            "listed for sale and will leave your closet once they sell, "
            "so you can't list another item right now.")
        return

    # only items that aren't already listed can be listed
    available_items = [item for item in clothes if not item["listed"]]

    if not available_items:
        say("\nyou have no items available to resell!")
        return

    say("\nchoose an item that you would like to sell.")

    item = select_clothing(available_items)

    if item is None:
        return

    say("\nyou have " + str(max_questions) + " questions available.\n")

    # keep asking until the player types a number from 1 to 20
    while True:

        choice = ask(
            "how many questions would you like to answer (1-"
            + str(max_questions) + ")? "
        ).strip()

        if choice.isdigit():

            question_count = int(choice)

            if 1 <= question_count <= max_questions:
                break      # valid answer, so leave the loop

        say("\nenter a number between 1 and " + str(max_questions) + ".\n")

    # running total of characters the player writes across all answers
    total_characters = 0

    say("\nlet's create your listing!")

    # questions[:question_count] is a "slice": just the first N
    # questions. enumerate gives us the position (i) of each one.
    for i, question in enumerate(questions[:question_count]):

        say("\nquestion " + str(i + 1) + " of " + str(question_count) + ":")
        say(question)

        answer = ask("your answer: ")

        # how the character count works:
        #   answer.split()         cuts the text into words, throwing
        #                          away all spaces/tabs/newlines
        #   "".join(...)           glues the words back together with
        #                          nothing between them
        #   len(...)               counts the characters that are left
        total_characters += len("".join(answer.split()))

    # work out the reward using the two calculator functions above
    selling_price = calculate_selling_price(question_count)
    selling_days = calculate_selling_time(total_characters)

    say("\nyour listing:")
    say("item: " + gold(item["name"]), indent_only=True)
    say("questions answered: " + str(question_count), indent_only=True)
    say("total characters (no spaces): " + str(total_characters),
        indent_only=True)

    confirm = ask(
        "\nwould you like to publish this listing? (yes/no): "
    ).strip().lower()

    # anything other than "yes" cancels. nothing has changed yet, so
    # cancelling is safe and costs no day.
    if confirm != "yes":
        say("\nlisting cancelled.")
        return

    say("\nlisting published!")
    say("selling price: $" + str(selling_price), indent_only=True)
    say("estimated selling time: " + str(selling_days) + " day(s)",
        indent_only=True)

    # mark the item as listed. since "item" is the same dictionary that
    # lives inside the clothes list, this change shows up there too.
    item["listed"] = True

    # remember the listing so process_sales() can count down its days
    pending_listings.append({
        "item": item,
        "price": selling_price,
        "days_left": selling_days
    })

    say("\nyour listing is now active! you can continue playing while "
        "you wait for it to sell.")

    advance_day()      # listing an item uses up a day


# ------- process the sales -------
# runs once every time a day passes. counts down each listing and
# sells the ones that reach 0 days.

def process_sales():

    # "global" is needed because we CHANGE money in here. without it,
    # Python would think money is a brand-new variable made inside
    # this function, and the real money would never change.
    global money

    # a list of listings that sold today. we collect them first and
    # remove them after the loop (changing a list while you loop over
    # it causes bugs)
    sold_items = []

    for listing in pending_listings:

        listing["days_left"] -= 1      # one day closer to selling

        if listing["days_left"] <= 0:

            item = listing["item"]

            money += listing["price"]      # get paid
            clothes.remove(item)           # the item leaves the closet
            sold_items.append(listing)     # remember to clean it up

            say("\ngood news! your " + gold(item["name"]) + " has sold! "
                "you earned $" + str(listing["price"]) + " and your "
                "money has been updated.")

    # now it's safe to remove the sold listings
    for listing in sold_items:
        pending_listings.remove(listing)


# ------- view active listings -------
# menu option f

def view_listings():

    if not pending_listings:
        say("\nyou don't have any active listings.")
        return

    say("\nyour active listings:\n")

    for listing in pending_listings:

        # listing["item"]["name"] means: from this listing, take its
        # "item" (a dictionary), then from that take its "name"
        say("item: " + gold(listing["item"]["name"]), indent_only=True)
        say("expected earnings: $" + str(listing["price"]),
            indent_only=True)
        say("days remaining: " + str(listing["days_left"]) + "\n",
            indent_only=True)

    ask("press ENTER to continue...")


# ------- advance game day -------
# called after every successful donate / resell / shop / thrift.

def advance_day():

    global game_day      # we change game_day, so we need "global"

    game_day += 1

    say("\na new day has passed! day " + str(game_day))

    process_sales()      # check if any listings sold


# ------- shopping catalog -------
# the list of brand-new items for sale. each item is a dictionary with
# a name and a price.

shopping_catalog = [

    {"name": "cashmere sweater", "price": 90},
    {"name": "leather jacket", "price": 85},
    {"name": "cowboy boots", "price": 80},
    {"name": "wool sweater", "price": 75},
    {"name": "denim jacket", "price": 65},
    {"name": "trench coat", "price": 80},
    {"name": "cotton t-shirt", "price": 30},
    {"name": "tank top", "price": 30},
    {"name": "v-neck long sleeve", "price": 30},
    {"name": "fleece jacket", "price": 40},
    {"name": "flowy top", "price": 37},
    {"name": "floral dress", "price": 50},
    {"name": "sunglasses", "price": 35}

]


# ------- shopping probabilities -------
# decides how you feel about a brand-new item, based on its price.

def shopping_feeling(price):

    # a random whole number from 1 to 100, like rolling a 100-sided die
    chance = random.randint(1, 100)

    if price >= 80:
        return "LOVE"          # $80+ is always LOVE

    elif price >= 50:

        # numbers 1-70 are a 70% chance, 71-100 are the other 30%
        if chance <= 70:
            return "LOVE"

        else:
            return "MEH"

    else:                      # under $50

        if chance <= 60:       # 60% chance
            return "LOVE"

        else:
            return "MEH"


# ------- shopping -------
# menu option c

def shop():

    global money      # we spend money in here, so we need "global"

    # the closet-full check happens first so the player isn't shown a
    # catalog they can't buy from
    if len(clothes) >= max_clothes:
        say("\nyour closet is full (" + str(max_clothes) + "/"
            + str(max_clothes) + ")! donate or sell something first.")
        return

    say("\nwelcome to the shopping catalog!\n")

    # show each catalog item with a number starting at 1
    for i, item in enumerate(shopping_catalog):

        say(str(i + 1) + ". " + item["name"] + " - $" + str(item["price"]),
            instant=True, indent_only=True)

    say("0. go back\n", instant=True, indent_only=True)

    # keep asking until the player picks a valid catalog number
    while True:

        choice = ask("what would you like to purchase? ").strip()

        if choice == "0":
            return

        if choice.isdigit():

            number = int(choice)

            if 1 <= number <= len(shopping_catalog):
                break      # valid, so leave the loop

        say("\nplease choose a valid catalog number.\n")

    # the loop above left us with a valid "number", so we can look up
    # the chosen item (minus 1, because lists start at 0)
    selected = shopping_catalog[number - 1]

    say("\nyou selected: " + gold(selected["name"]))
    say("price: $" + str(selected["price"]) + "\n")

    # can the player afford it? if not, stop. no day passes.
    if money < selected["price"]:
        say("unfortunately, you don't have enough money!")
        return

    confirm = ask(
        "would you like to purchase this item? (yes/no): "
    ).strip().lower()

    if confirm != "yes":
        say("\npurchase cancelled.")
        return

    money -= selected["price"]      # pay for it

    # roll the dice to see how the player feels about it
    feeling = shopping_feeling(selected["price"])

    # add the new item to the closet
    clothes.append({
        "name": selected["name"],
        "feeling": feeling,
        "listed": False
    })

    say("\ncongrats on your purchase! you bought " + gold(selected["name"])
        + " for $" + str(selected["price"]) + ".")

    if feeling == "LOVE":
        say("you LOVE your new item!")

    else:
        say("you feel MEH about your new item.")

    advance_day()      # shopping uses up a day


# ------- thrifting catalog -------
# secondhand items: cheaper, but they can turn out to be DISLIKE.

thrift_catalog = [

    {"name": "vintage leather jacket", "price": 35},
    {"name": "90s levi jeans", "price": 29},
    {"name": "secondhand wool sweater", "price": 27},
    {"name": "fun christmas sweater", "price": 23},
    {"name": "vintage floral dress", "price": 25},
    {"name": "grandma's old cardigan", "price": 22},
    {"name": "graphic t-shirt", "price": 17},
    {"name": "old denim shorts", "price": 14},
    {"name": "handmade scarf", "price": 10},
    {"name": "vintage red tank top", "price": 14},
    {"name": "sparkly silver halter top", "price": 19},

]


# ------- thrifting probabilities -------
# works like shopping_feeling(), but with 3 possible outcomes. the
# cheaper the item, the riskier it is.

def thrifting_feeling(price):

    chance = random.randint(1, 100)

    if price >= 27:            # $27-$35: 50% LOVE, 50% MEH

        if chance <= 50:
            return "LOVE"

        else:
            return "MEH"

    elif price >= 20:          # $20-$26: 40% LOVE, 45% MEH, 15% DISLIKE

        if chance <= 40:       # 1-40   (40%)
            return "LOVE"

        elif chance <= 85:     # 41-85  (45%)
            return "MEH"

        else:                  # 86-100 (15%)
            return "DISLIKE"

    else:                      # $10-$19: 5% LOVE, 65% MEH, 30% DISLIKE

        if chance <= 5:        # 1-5    (5%)
            return "LOVE"

        elif chance <= 70:     # 6-70   (65%)
            return "MEH"

        else:                  # 71-100 (30%)
            return "DISLIKE"


# ------- thrifting -------
# menu option d. it works almost exactly like shop().

def thrift():

    global money

    if len(clothes) >= max_clothes:
        say("\nyour closet is full (" + str(max_clothes) + "/"
            + str(max_clothes) + ")! donate or sell something first.")
        return

    say("\nwelcome to the thrift store!\n")

    for i, item in enumerate(thrift_catalog):

        say(str(i + 1) + ". " + item["name"] + " - $" + str(item["price"]),
            instant=True, indent_only=True)

    say("0. go back\n", instant=True, indent_only=True)

    while True:

        choice = ask("what would you like to purchase? ").strip()

        if choice == "0":
            return

        if choice.isdigit():

            number = int(choice)

            if 1 <= number <= len(thrift_catalog):
                break

        say("\nplease choose a valid catalog number.\n")

    selected = thrift_catalog[number - 1]

    # NOTE: this is the older version of the "you selected" lines. it
    # has no gold() on the name, and the "\n" in the middle gets turned
    # into a space by textwrap (see the note in say()).
    say("\nyou selected: " + selected["name"] + "\nprice: $"
        + str(selected["price"]) + "\n")

    if money < selected["price"]:
        say("unfortunately, you don't have enough money!")
        return

    confirm = ask(
        "would you like to purchase this item? (yes/no): "
    ).strip().lower()

    if confirm != "yes":
        say("\npurchase cancelled.")
        return

    money -= selected["price"]

    feeling = thrifting_feeling(selected["price"])

    clothes.append({
        "name": selected["name"],
        "feeling": feeling,
        "listed": False
    })

    say("\nyou have completed your thrift purchase! you spent $"
        + str(selected["price"]) + ".")

    # thrifting has THREE possible results, so we need an elif
    if feeling == "LOVE":
        say("amazing! you LOVE your new find!")

    elif feeling == "MEH":
        say("you feel MEH about your new find.")

    else:
        say("oh no! you DISLIKE your new find!")

    advance_day()


# ------- check winning conditions (ending) -------
# runs at the start of every menu loop. returns True if the player won.

def check_win():

    love, meh, dislike = count_feelings()

    # BOTH conditions must be true for the "and" to pass
    if dislike == 0 and love > meh:

        # "=" * 48 makes a gold line of 48 equal signs (ending banner)
        print("\n" + GOLD + "=" * 48 + RESET)

        say("you did it!", color=GOLD)
        say("you have optimized your wardrobe! you have no DISLIKE items "
            "and more LOVE items than MEH items.")

        show_inventory()

        print(GOLD + "=" * 48 + RESET)

        return True      # tells game_loop() "the player won"

    return False         # keep playing


# ------- main menu -------
# shows the inventory box and the list of choices (everything instant,
# since the menu appears again and again).

def show_menu():

    show_inventory()

    say("what would you like to do?\n", instant=True)

    say("your 4 main options:", instant=True)
    say("a) donate", instant=True, indent_only=True)
    say("b) resell", instant=True, indent_only=True)
    say("c) shop", instant=True, indent_only=True)
    say("d) thrift\n", instant=True, indent_only=True)

    say("these options are not the main 4 and will not result in "
        "progressing a day:", instant=True)
    say("e) view your closet", instant=True, indent_only=True)
    say("f) view active listings", instant=True, indent_only=True)
    say("g) exit game", instant=True, indent_only=True)


# ------- put it all together ---> main game loop -------
# this is the "heart" of the game. it repeats forever: check for a
# win, show the menu, read a choice, run the matching function.

def game_loop():

    while True:

        # if the player has won, leave the loop (the game ends)
        if check_win():
            break

        show_menu()

        # .lower() means "A" and "a" both work
        choice = ask("\nenter your choice: ").strip().lower()

        # each letter runs one of the functions above. after that
        # function finishes, the loop goes back to the top.
        if choice == "a":
            donate()

        elif choice == "b":
            resell()

        elif choice == "c":
            shop()

        elif choice == "d":
            thrift()

        elif choice == "e":
            view_closet()

        elif choice == "f":
            view_listings()

        elif choice == "g":

            # the exit message (also gold, like the win banner)
            print("\n" + GOLD + "=" * 48 + RESET)

            say("thank you for playing the wardrobe of riches!", color=GOLD)

            show_inventory()

            print(GOLD + "=" * 48 + RESET)

            break      # leaves the loop, which ends the game

        else:
            # they typed something that isn't a-g
            say("\nsorry that's not a choice! please enter a letter "
                "between a and g.")
            time.sleep(1)


# ------- start of game -------
# these 3 lines run after everything above has been defined.
# up to this point Python was only learning the recipes; here it
# finally uses them.

show_inventory()    # show the starting inventory box

show_rules()        # explain the game

game_loop()         # start the main loop (runs until win or exit)