#
# Milestone3.py - This is the Python code template used to 
# setup the structure for Milestone 3. In this milestone, you need
# to demonstrate the capability to productively display a message
# in Morse code utilizing the Red and Blue LEDs. The message should
# change between SOS and OK when the button is pressed using a state
# machine.
#
# This code works with the test circuit that was built for module 5.
#
#------------------------------------------------------------------
# Change History
#------------------------------------------------------------------
# Version   |   Description
#------------------------------------------------------------------
#    1          Initial Development
#------------------------------------------------------------------

##
## Imports required to handle our Button, and our LED devices
##
from gpiozero import Button, LED

##
## Imports required to allow us to build a fully functional state machine
##
from statemachine import StateMachine, State

##
## Import required to allow us to pause for a specified length of time
##
from time import sleep

##
## These are the packages that we need to pull in so that we can work
## with the GPIO interface on the Raspberry Pi board and work with
## the 16x2 LCD display
##
import board
import digitalio
import adafruit_character_lcd.character_lcd as characterlcd

from threading import Thread

##
## DEBUG flag - boolean value to indicate whether or not to print 
## status messages on the console of the program
## 
DEBUG = True


##
## ManagedDisplay - Class intended to manage the 16x2 Display
##
class ManagedDisplay():
    def __init__(self):
        self.lcd_rs = digitalio.DigitalInOut(board.D17)
        self.lcd_en = digitalio.DigitalInOut(board.D27)
        self.lcd_d4 = digitalio.DigitalInOut(board.D5)
        self.lcd_d5 = digitalio.DigitalInOut(board.D6)
        self.lcd_d6 = digitalio.DigitalInOut(board.D13)
        self.lcd_d7 = digitalio.DigitalInOut(board.D26)

        self.lcd_columns = 16
        self.lcd_rows = 2

        self.lcd = characterlcd.Character_LCD_Mono(
            self.lcd_rs, self.lcd_en,
            self.lcd_d4, self.lcd_d5, self.lcd_d6, self.lcd_d7,
            self.lcd_columns, self.lcd_rows
        )

        self.lcd.clear()

    def cleanupDisplay(self):
        self.lcd.clear()
        self.lcd_rs.deinit()
        self.lcd_en.deinit()
        self.lcd_d4.deinit()
        self.lcd_d5.deinit()
        self.lcd_d6.deinit()
        self.lcd_d7.deinit()

    def clear(self):
        self.lcd.clear()

    def updateScreen(self, message):
        self.lcd.clear()
        self.lcd.message = message


##
## CWMachine - State machine to transmit Morse messages.
##
class CWMachine(StateMachine):
    "A state machine designed to display morse code messages"

    ##
    ## Our two LEDs, utilizing GPIO 18, and GPIO 23
    ##
    redLight = LED(18)   # dot
    blueLight = LED(23)  # dash

    ##
    ## Messages
    ##
    message1 = 'SOS'
    message2 = 'OK'
    activeMessage = message1

    ##
    ## pendingToggle - button press queues a message change.
    ## Requirement: do NOT interrupt current message; apply next pass.
    ##
    pendingToggle = False

    ##
    ## endTransmission - stop flag
    ##
    endTransmission = False

    ##
    ## States
    ##
    off = State(initial=True)
    dot = State()
    dash = State()
    dotDashPause = State()
    letterPause = State()
    wordPause = State()

    ##
    ## Initialize display
    ##
    screen = ManagedDisplay()

    ##
    ## Morse dictionary
    ##
    morseDict = {
        "A": ".-", "B": "-...", "C": "-.-.", "D": "-..",
        "E": ".", "F": "..-.", "G": "--.", "H": "....",
        "I": "..", "J": ".---", "K": "-.-", "L": ".-..",
        "M": "--", "N": "-.", "O": "---", "P": ".--.",
        "Q": "--.-", "R": ".-.", "S": "...", "T": "-",
        "U": "..-", "V": "...-", "W": ".--", "X": "-..-",
        "Y": "-.--", "Z": "--..", "0": "-----", "1": ".----",
        "2": "..---", "3": "...--", "4": "....-", "5": ".....",
        "6": "-....", "7": "--...", "8": "---..", "9": "----.",
        "+": ".-.-.", "-": "-....-", "/": "-..-.", "=": "-...-",
        ":": "---...", ".": ".-.-.-", "$": "...-..-", "?": "..--..",
        "@": ".--.-.", "&": ".-...", "\"": ".-..-.", "_": "..--.-",
        "|": "--...-", "(": "-.--.-", ")": "-.--.-"
    }

    ##
    ## Events (toggle style: state <-> off)
    ##
    doDot = (off.to(dot) | dot.to(off))
    doDash = (off.to(dash) | dash.to(off))
    doDDP = (off.to(dotDashPause) | dotDashPause.to(off))
    doLP = (off.to(letterPause) | letterPause.to(off))
    doWP = (off.to(wordPause) | wordPause.to(off))

    ##
    ## State actions
    ##
    def on_enter_dot(self):
        # Dot: red on for 500ms
        self.redLight.blink(on_time=0.5, off_time=0.0, n=1, background=False)
        if DEBUG:
            print("* Changing state to red - dot")

    def on_exit_dot(self):
        # Ensure red off
        self.redLight.off()

    def on_enter_dash(self):
        # Dash: blue on for 1500ms
        self.blueLight.blink(on_time=1.5, off_time=0.0, n=1, background=False)
        if DEBUG:
            print("* Changing state to blue - dash")

    def on_exit_dash(self):
        # Ensure blue off
        self.blueLight.off()

    def on_enter_dotDashPause(self):
        # Pause between symbols: 250ms
        sleep(0.25)
        if DEBUG:
            print("* Pausing Between Dots/Dashes - 250ms")

    def on_exit_dotDashPause(self):
        pass

    def on_enter_letterPause(self):
        # Pause between letters: 750ms
        sleep(0.75)
        if DEBUG:
            print("* Pausing Between Letters - 750ms")

    def on_exit_letterPause(self):
        pass

    def on_enter_wordPause(self):
        # Pause between words: 3000ms
        sleep(3.0)
        if DEBUG:
            print("* Pausing Between Words - 3000ms")

    def on_exit_wordPause(self):
        pass

    ##
    ## toggleMessage - switch between SOS and OK
    ##
    def toggleMessage(self):
        if self.activeMessage == self.message1:
            self.activeMessage = self.message2
        else:
            self.activeMessage = self.message1

        if DEBUG:
            print(f"* Toggling active message to: {self.activeMessage} ")

    ##
    ## processButton - queue toggle (do not interrupt current message)
    ##
    def processButton(self):
        print('*** processButton (queued)')
        self.pendingToggle = True

    ##
    ## run - kickoff transmit in separate thread
    ##
    def run(self):
        myThread = Thread(target=self.transmit, daemon=True)
        myThread.start()

    ##
    ## transmit - continuously send a message
    ##
    def transmit(self):
        while not self.endTransmission:

            # Show active message on LCD
            self.screen.updateScreen(f"Sending:\n{self.activeMessage}")

            # Parse message for words
            wordList = self.activeMessage.split()

            lenWords = len(wordList)
            wordsCounter = 1

            for word in wordList:
                lenWord = len(word)
                wordCounter = 1

                for char in word:
                    morse = self.morseDict.get(char.upper())

                    # Skip unknown characters
                    if morse is None:
                        continue

                    lenMorse = len(morse)
                    morseCounter = 1

                    for symbol in morse:
                        # Dot or dash (IMPORTANT: toggle back to OFF after each symbol)
                        if symbol == ".":
                            self.doDot()   # off -> dot (blink)
                            self.doDot()   # dot -> off
                        elif symbol == "-":
                            self.doDash()  # off -> dash (blink)
                            self.doDash()  # dash -> off

                        # Pause between symbols (toggle pause on/off)
                        if morseCounter < lenMorse:
                            self.doDDP()   # off -> dotDashPause (sleep)
                            self.doDDP()   # dotDashPause -> off
                            morseCounter += 1

                    # Pause between letters (toggle pause on/off)
                    if wordCounter < lenWord:
                        self.doLP()       # off -> letterPause
                        self.doLP()       # letterPause -> off
                        wordCounter += 1

                # Pause between words (toggle pause on/off)
                if wordsCounter < lenWords:
                    self.doWP()           # off -> wordPause
                    self.doWP()           # wordPause -> off
                    wordsCounter += 1

            # End of full message pass: apply queued toggle now
            if self.pendingToggle:
                self.toggleMessage()
                self.pendingToggle = False

        # Cleanup LCD on exit
        self.screen.cleanupDisplay()


##
## Initialize our State Machine, and begin transmission
##
cwMachine = CWMachine()
cwMachine.run()

##
## greenButton - tied to GPIO 24
##
greenButton = Button(24)  # optional: Button(24, bounce_time=0.1)
greenButton.when_pressed = cwMachine.processButton

##
## Repeat until CTRL-C
##
repeat = True

while repeat:
    try:
        if DEBUG:
            print("Killing time in a loop...")

        sleep(20)

    except KeyboardInterrupt:
        print("Cleaning up. Exiting...")

        repeat = False
        cwMachine.endTransmission = True
        sleep(1)
